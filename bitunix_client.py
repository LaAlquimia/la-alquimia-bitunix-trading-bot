import os
import time
import uuid
import hashlib
import json
import requests
from typing import Dict, Any, Optional

class BitunixFuturesClient:
    """
    Cliente API personalizado para los Futuros Perpetuos de Bitunix.
    Basado en la especificación oficial de OpenAPI de Bitunix.
    """
    BASE_URL = "https://fapi.bitunix.com"

    def __init__(self, api_key: str, secret_key: str):
        self.api_key = api_key
        self.secret_key = secret_key

    def _generate_nonce(self) -> str:
        """Genera un string aleatorio de 32 caracteres (nonce)."""
        return uuid.uuid4().hex

    def _generate_timestamp(self) -> str:
        """Genera un timestamp en milisegundos (UTC)."""
        return str(int(time.time() * 1000))

    def _sign(self, nonce: str, timestamp: str, query_params: str, body: str) -> str:
        """
        Genera la firma utilizando el proceso de doble SHA256 requerido por Bitunix Futures:
        1. digest = SHA256(nonce + timestamp + api_key + sorted_query_params_as_is + body)
        2. sign = SHA256(digest + secret_key)
        """
        digest_input = nonce + timestamp + self.api_key + query_params + body
        
        # Encriptación nivel 1
        digest = hashlib.sha256(digest_input.encode('utf-8')).hexdigest()
        
        # Encriptación nivel 2 usando la SecretKey
        sign_input = digest + self.secret_key
        signature = hashlib.sha256(sign_input.encode('utf-8')).hexdigest()
        return signature

    def _send_request(self, method: str, path: str, params: Optional[Dict[str, Any]] = None, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Método genérico para enviar peticiones REST firmadas a la API de Futuros.
        """
        nonce = self._generate_nonce()
        timestamp = self._generate_timestamp()

        # Procesamiento de query parameters (GET). Deben concatenarse en formato clave-valor sin codificar o urlencode normal depende del endpoint.
        # Según la documentación y correcciones validadas de StackOverflow para Bitunix:
        # Los query parameters ordenados en ASCII se concatenan de forma directa en formato 'clave1valor1clave2valor2...' para el digest_input.
        query_params_str = ""
        url_query_str = ""
        if params:
            sorted_keys = sorted(params.keys())
            # Concatenar para digest del sign 'id1uid200'
            query_params_str = "".join([f"{k}{params[k]}" for k in sorted_keys])
            # Concatenar para la URL real
            url_query_str = "?" + "&".join([f"{k}={params[k]}" for k in sorted_keys])

        # Procesamiento del cuerpo (POST). Recordando eliminar espacios y ordenar llaves.
        body_str = ""
        if data:
            # Separadores sin espacios comprimidos para cumplir la regla "remove all spaces"
            body_str = json.dumps(data, separators=(',', ':'), sort_keys=True)

        # Generar firma
        signature = self._sign(nonce, timestamp, query_params_str, body_str)

        # Configuración de Headers
        headers = {
            "api-key": self.api_key,
            "nonce": nonce,
            "timestamp": timestamp,
            "sign": signature,
            "Content-Type": "application/json"
        }

        url = f"{self.BASE_URL}{path}{url_query_str}"

        # Realizar llamada HTTP
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, data=body_str if data else None, timeout=10)
            else:
                raise ValueError(f"Método HTTP no soportado: {method}")

            if response.status_code != 200:
                return {
                    "code": response.status_code,
                    "msg": f"HTTP Error: {response.text}",
                    "data": None
                }

            return response.json()
        except Exception as e:
            return {
                "code": -1,
                "msg": f"Excepción al enviar petición: {str(e)}",
                "data": None
            }

    # --- ENDPOINTS ---

    def get_account_balance(self, margin_coin: str = "USDT") -> Dict[str, Any]:
        """
        Obtiene el balance de la cuenta de futuros de una moneda específica.
        Endpoint: GET /api/v1/futures/account
        """
        return self._send_request(
            method="GET",
            path="/api/v1/futures/account",
            params={"marginCoin": margin_coin}
        )

    def get_kline(self, symbol: str, interval: str, limit: int = 100) -> Dict[str, Any]:
        """
        Obtiene los datos de K-lines (velas japonesas) para un par de futuros.
        Endpoint: GET /api/v1/futures/market/kline
        """
        params = {
            "symbol": symbol,
            "interval": interval,
            "limit": limit
        }
        return self._send_request(
            method="GET",
            path="/api/v1/futures/market/kline",
            params=params
        )

    def get_tickers(self, symbols: Optional[str] = None) -> Dict[str, Any]:
        """
        Obtiene los precios agregados de los pares de futuros de Bitunix.
        Endpoint: GET /api/v1/futures/market/tickers
        """
        params = {}
        if symbols:
            params["symbols"] = symbols
        return self._send_request(
            method="GET",
            path="/api/v1/futures/market/tickers",
            params=params if symbols else None
        )

    def get_positions(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Obtiene las posiciones abiertas actuales del usuario.
        Endpoint: GET /api/v1/futures/position/get_history_positions (o similar para activas)
        En la documentación Bitunix de Lumibot y Crodl se usa para chequear balance y posiciones.
        Utilizaremos el endpoint de pending_positions o las actuales según la especificación OpenAPI.
        """
        # Para consultar posiciones abiertas:
        # Bitunix tiene /api/v1/futures/position/get_pending_positions o similar
        # Usaremos el endpoint estándar para posiciones activas.
        # Si no lo requiere, puede retornar posiciones con este helper:
        return self._send_request(
            method="GET",
            path="/api/v1/futures/position/get_pending_positions",
            params={"symbol": symbol} if symbol else None
        )

    def place_order(self, symbol: str, qty: str, side: str, trade_side: str, order_type: str, price: Optional[str] = None, position_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Coloca una orden de futuros perpetuos USDT.
        Endpoint: POST /api/v1/futures/trade/place_order
        Parámetros:
        - symbol: i.e. "BTCUSDT"
        - qty: cantidad en crypto base i.e. "0.001"
        - side: "BUY" o "SELL"
        - tradeSide: "OPEN" para abrir, "CLOSE" para cerrar
        - orderType: "MARKET" o "LIMIT"
        - price: Opcional, requerido solo si orderType es LIMIT
        - positionId: Opcional, requerido solo si tradeSide es CLOSE (Hedge mode)
        """
        data = {
            "symbol": symbol,
            "qty": qty,
            "side": side,
            "tradeSide": trade_side,
            "orderType": order_type
        }
        if order_type.upper() == "LIMIT" and price:
            data["price"] = price
        if trade_side.upper() == "CLOSE" and position_id:
            data["positionId"] = str(position_id)

        return self._send_request(
            method="POST",
            path="/api/v1/futures/trade/place_order",
            data=data
        )

    def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Obtiene todas las órdenes abiertas (pendientes).
        Endpoint: GET /api/v1/futures/trade/get_pending_orders
        """
        params = {}
        if symbol:
            params["symbol"] = symbol
        return self._send_request(
            method="GET",
            path="/api/v1/futures/trade/get_pending_orders",
            params=params
        )

    def cancel_order(self, order_id: str, symbol: str) -> Dict[str, Any]:
        """
        Cancela una orden activa de futuros.
        Endpoint: POST /api/v1/futures/trade/cancel_orders
        """
        data = {
            "symbol": symbol,
            "orderList": [{"orderId": order_id}]
        }
        return self._send_request(
            method="POST",
            path="/api/v1/futures/trade/cancel_orders",
            data=data
        )

    def cancel_all_orders(self, symbol: str = "SOLUSDT") -> Dict[str, Any]:
        """
        Cancela todas las órdenes activas de futuros para un símbolo.
        Endpoint: POST /api/v1/futures/trade/cancel_all_orders
        """
        data = {"symbol": symbol}
        return self._send_request(
            method="POST",
            path="/api/v1/futures/trade/cancel_all_orders",
            data=data
        )
