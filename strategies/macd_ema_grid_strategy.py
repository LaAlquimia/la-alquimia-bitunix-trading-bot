import time
import pandas as pd
from strategies import BaseStrategy


class MACDEMAGridStrategy(BaseStrategy):
    def __init__(self, client, logger):
        super().__init__(client, logger)
        self.symbol = "SOLUSDT"
        self.interval = "1m"
        self.qty = "1"
        self.macd_fast = 12
        self.macd_slow = 26
        self.macd_signal = 9
        self.volume_period = 20
        self.grid_levels = 10
        self.fee_rate = 0.0008
        self.grid_precision = 4
        self.last_signal = None

    def _parse_ohlcv(self, klines):
        opens, highs, lows, closes, volumes = [], [], [], [], []
        # En Bitunix OpenAPI, los ticks de klines devueltos vienen comúnmente ordenados de más nuevo (índice 0) a más viejo.
        # Volteamos el orden para que nuestras funciones de EMA y MACD calculen correctamente de manera acumulativa (de más viejo a más nuevo).
        for k in klines:
            if isinstance(k, dict):
                opens.append(float(k.get("o", k.get("open", 0))))
                highs.append(float(k.get("h", k.get("high", 0))))
                lows.append(float(k.get("l", k.get("low", 0))))
                closes.append(float(k.get("c", k.get("close", 0))))
                volumes.append(float(k.get("v", k.get("baseVol", k.get("volume", 0)))))
            elif isinstance(k, (list, tuple)) and len(k) >= 6:
                opens.append(float(k[1]))
                highs.append(float(k[2]))
                lows.append(float(k[3]))
                closes.append(float(k[4]))
                volumes.append(float(k[5]))
        
        # Voltear listas para ordenar de más viejo a más nuevo
        opens.reverse()
        highs.reverse()
        lows.reverse()
        closes.reverse()
        volumes.reverse()
        
        return opens, highs, lows, closes, volumes

    def _calc_ema(self, series, period):
        return series.ewm(span=period, adjust=False).mean()

    def _calc_macd(self, closes):
        ema_fast = self._calc_ema(closes, self.macd_fast)
        ema_slow = self._calc_ema(closes, self.macd_slow)
        macd_line = ema_fast - ema_slow
        signal_line = self._calc_ema(macd_line, self.macd_signal)
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    def _calc_avg_pct_variation(self, highs, lows):
        diffs = [(h - l) / l for h, l in zip(highs, lows) if l > 0]
        return pd.Series(diffs).mean() if diffs else 0.001

    def _cancel_all_orders(self):
        self.client.cancel_all_orders(self.symbol)

    def _close_position(self, qty, side, position_id=None):
        close_side = "SELL" if side == "LONG" else "BUY"
        res = self.client.place_order(self.symbol, qty, close_side, "CLOSE", "MARKET", position_id=position_id)
        if res.get("code") == 0:
            self.logger.info(f"[{self.name}] Cerrado {side} x{qty}")
        else:
            self.logger.error(f"[{self.name}] Error cerrando: {res}")

    def _open_position(self, side):
        res = self.client.place_order(self.symbol, self.qty, side, "OPEN", "MARKET")
        if res.get("code") != 0:
            self.logger.error(f"[{self.name}] Error abriendo {side}: {res}")
            return None
        data = res.get("data", {})
        if isinstance(data, dict):
            price = float(data.get("price", data.get("avgPrice", 0)))
            return price if price > 0 else None
        return None

    def _place_grid_orders(self, side, entry_price, avg_pct_var, position_id=None):
        grid_step = avg_pct_var / self.grid_precision
        grid_qty = str(round(float(self.qty) / self.grid_levels, 6))
        # Para cerrar se usa el side opuesto al de apertura
        grid_tp_side = "SELL" if side == "BUY" or side == "LONG" else "BUY"
        for i in range(self.grid_levels):
            if side == "BUY" or side == "LONG":
                tp_price = entry_price * (1 + self.fee_rate + grid_step * i)
            else:
                tp_price = entry_price * (1 - self.fee_rate - grid_step * i)
            tp_price_str = f"{tp_price:.4f}"
            res = self.client.place_order(
                self.symbol, grid_qty, grid_tp_side, "CLOSE", "LIMIT", price=tp_price_str, position_id=position_id
            )
            if res.get("code") == 0:
                self.logger.info(
                    f"[{self.name}] Grid {i+1}/{self.grid_levels} "
                    f"TP {side} @ {tp_price_str}"
                )
            else:
                self.logger.error(f"[{self.name}] Error grid {i+1}: {res}")

    def _get_position_info(self):
        res = self.client.get_positions(self.symbol)
        if res.get("code") != 0:
            return None, 0, None
        data = res.get("data")
        if isinstance(data, list):
            for pos in data:
                if isinstance(pos, dict) and pos.get("symbol") == self.symbol:
                    qty = float(pos.get("qty", 0))
                    # Buscamos el lado (BUY es LONG, SELL es SHORT)
                    side = pos.get("side", "")
                    pos_side = "LONG" if side == "BUY" else "SHORT" if side == "SELL" else None
                    pos_id = pos.get("positionId")
                    if qty > 0:
                        return pos_side, qty, pos_id
        return None, 0, None

    def on_init(self):
        self.logger.info(
            f"[{self.name}] {self.symbol} {self.interval} "
            f"MACD({self.macd_fast},{self.macd_slow},{self.macd_signal}) "
            f"Grid={self.grid_levels} Qty={self.qty} Fee={self.fee_rate*100:.3f}%"
        )

    def on_tick(self):
        limit = 200 + self.macd_slow + self.macd_signal + 20
        res = self.client.get_kline(self.symbol, self.interval, limit)
        if res.get("code") != 0 or not res.get("data"):
            return

        klines = res["data"]
        opens, highs, lows, closes, volumes = self._parse_ohlcv(klines)
        if len(closes) < 200:
            return

        closes_s = pd.Series(closes)
        volumes_s = pd.Series(volumes)

        macd_line, signal_line, histogram = self._calc_macd(closes_s)
        current_price = closes[-1]
        current_vol = volumes_s.iloc[-1]

        macd_bullish = macd_line.iloc[-1] > signal_line.iloc[-1]
        
        # Filtro de volumen: Comparamos el volumen de la última vela cerrada con la media de las últimas 20 velas.
        vol_avg_20 = volumes_s.tail(self.volume_period).mean()
        volume_ok = current_vol > vol_avg_20
        avg_pct_var = self._calc_avg_pct_variation(highs[-200:], lows[-200:])

        self.logger.info(
            f"[{self.name}] "
            f"{'BULL' if macd_bullish else 'BEAR'} "
            f"Vol={current_vol:.0f}/Avg={vol_avg_20:.0f} (Volume_OK={volume_ok}) "
            f"Prc={current_price:.4f} "
            f"AvgVar={avg_pct_var*100:.4f}%"
        )

        # Generar señal usando el filtro de volumen de 20 períodos solicitado por el usuario
        signal = "BUY" if macd_bullish and volume_ok else "SELL"
        pos_side, pos_qty, pos_id = self._get_position_info()

        if pos_qty == 0:
            self._cancel_all_orders()
            self.logger.info(f"[{self.name}] Entrando {signal} (sin posicion)")
            entry_price = self._open_position(signal)
            if entry_price is None:
                entry_price = current_price
            
            # Ahora buscamos el positionId para las órdenes de TP límite después de la apertura de mercado
            time.sleep(1) # Esperar un segundo a que se registre la posición en el exchange
            new_pos_side, new_pos_qty, new_pos_id = self._get_position_info()
            if avg_pct_var > 0:
                self._place_grid_orders(signal, entry_price, avg_pct_var, position_id=new_pos_id)
            self.last_signal = signal

        elif signal != self.last_signal:
            self.logger.info(
                f"[{self.name}] Senal cambio: {self.last_signal} -> {signal}"
            )
            self._cancel_all_orders()
            self._close_position(str(pos_qty), pos_side, position_id=pos_id)
            entry_price = self._open_position(signal)
            if entry_price is None:
                entry_price = current_price
            
            # Esperar a que se actualice la posición en el exchange
            time.sleep(1)
            new_pos_side, new_pos_qty, new_pos_id = self._get_position_info()
            if avg_pct_var > 0:
                self._place_grid_orders(signal, entry_price, avg_pct_var, position_id=new_pos_id)
            self.last_signal = signal
