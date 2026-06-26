# Bitunix Perpetual Futures Algorithmic Trading Bot

Refereal (#https://www.bitunix.com/register?vipCode=Laalquimia)

🌐 **Language / Idioma**: [🇪🇸 Leer en Español (#Español)](#bot-de-trading-algorítmico-de-futuros-perpetuos---bitunix-español)

An advanced, production-grade, and fully automated algorithmic trading system for trading USDT-Margined perpetual futures on the **Bitunix** exchange using Python.

Built with a modular architecture, this project features a high-security Double SHA-256 request signing engine that adheres strictly to the official Bitunix Futures OpenAPI. It supports dynamic strategy discovery, live technical analysis indicators (via Pandas), and real-time execution loops focused on volume generation.

---

## 🚀 Key Features

*   **Secure Authentication Engine**: Implements a bulletproof, dual-stage HMAC SHA-256 signature algorithm to authorize private REST requests without failures.
*   **Dynamic Strategy Loading**: Strategical blueprints are discovered, parsed, validated, and hot-loaded at runtime from the `strategies/` directory without altering the core system.
*   **Production-Grade Volume Strategy**:
    *   `MACDEMAGridStrategy`: Highly aggressive MACD trend strategy running on a fast-paced **1-minute chart** designed to generate high volumes. It deploys an automated 10-level Limit take-profit grid utilizing dynamic pricing spaces.
*   **Live execution & Real Order Routing**: Handles real-time K-Line fetching, open positions checking, and market/limit order placements seamlessly.
*   **Operational Utilities**: Includes auxiliary scripts like `cancel_orders.py` to wipe pending limit orders instantly.
*   **Robust Diagnostic Logger**: Concurrent logging outputs structural logs to both standard outputs and local filesystem (`trading_bot.log`).

---

## 📂 Project Structure

```text
.
├── .env                              # Safe file storing sensitive API Keys (Git ignored)
├── .env.example                      # Production-ready configuration template
├── requirements.txt                  # Python dependency manifest (Pandas, Requests, Dotenv)
│
├── bitunix_client.py                 # Custom REST API client managing HTTP actions & Double SHA-256 Signatures
├── run_bot.py                        # Central Orchestrator: Validates balance, loads strategies, runs the tick loop
├── cancel_orders.py                  # Utility script to cancel all active pending orders
│
└── strategies/                       # Modular directory holding your custom algorithmic trading strategies
    ├── __init__.py                   # Standardizes the BaseStrategy blueprint
    └── macd_ema_grid_strategy.py     # Aggressive Strategy: Maximum Volume MACD + 10-Level TP Grid (1m SOLUSDT)
```

---

## ⚡ Active Strategy Logic

### `MACDEMAGridStrategy` (Maximum Volume MACD + Grid TP)
Operates on the **1-minute chart** optimized for Solana (`SOLUSDT`) and designed to generate the **maximum amount of trading volumes** by capturing every momentum swing:
*   **Fast Momentum Signals**:
    *   Tracks fast market directional shifts looking for `MACD Line` crossovers relative to `Signal Line` on a quick **1m chart**.
    *   Bypasses rigid volume indicators to trade every single structural shift, resulting in constant, high-frequency execution to maximize turnover.
*   **Profit Distribution (Grid Trading)**:
    *   Once a position is filled via market execution, the strategy calculates the **Average Percentage Variation** of the recent 200 candles.
    *   It automatically deploys up to **10 concurrent limit orders (grid)** spaced dynamically, guaranteeing structured profit collection as the price moves.

---

## 📝 Installation & Configuration

### 1. Clone the repository and install dependencies
Use Python 3.10+ (tested on Python 3.14). Create a virtual environment and load the requirements:
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### 2. Set Up Environment Variables
Copy the template to create a secure, ignored `.env` file:
```bash
cp .env.example .env
```
Open `.env` and fill in your actual credentials:
```env
BITUNIX_API_KEY=your_api_key_here
BITUNIX_SECRET_KEY=your_secret_key_here

# Solana trading quantity per signal order (e.g., 1 SOL)
TRADING_QTY_SOL=1
```

### 3. Execution

Execute the orchestrator to start the automated trading bot loop:
```bash
python3 run_bot.py
```

To cancel all pending orders on `SOLUSDT` (useful for emergencies or restarting grids):
```bash
python3 cancel_orders.py
```

---

## 🛠| Developing Custom Strategies

Creating new strategies is extremely straightforward. The orchestrator `run_bot.py` is configured to dynamically import any classes inheriting from `BaseStrategy` inside the `strategies/` folder.

1.  Create a file under `strategies/my_strategy.py`.
2.  Inherit from `BaseStrategy` (found in `strategies/__init__.py`).
3.  Write your market scanning and order workflows inside `on_init()` and `on_tick()`.

```python
import pandas as pd
from strategies import BaseStrategy

class MyCustomStrategy(BaseStrategy):
    def on_init(self):
        self.symbol = "BTCUSDT"
        self.logger.info(f"Custom Strategy Active for {self.symbol}!")

    def on_tick(self):
        # 1. Fetch live market KLines
        res = self.client.get_kline(self.symbol, "15m", limit=50)
        if res.get("code") == 0 and res.get("data"):
            klines = res["data"]
            # 2. Embed your custom quantitative calculations
            # 3. Request order placements:
            # self.client.place_order(self.symbol, "0.001", "BUY", "OPEN", "MARKET")
            pass
```

The system will locate, configure, and append `MyCustomStrategy` to the main execution tick loop automatically.

---

## 🔒 Security & Signed Requests

Bitunix Futures enforces a unique, robust dual-stage cryptographic authentication flow handled automatically inside `bitunix_client.py`:

```text
Digest = SHA256(Nonce + Timestamp + API Key + SortQueryParams + JSONBody)
Signature = SHA256(Digest + SecretKey)
```

*   `Nonce`: A UUID hex string created uniquely per request.
*   `Timestamp`: Unix epoch milliseconds.
*   `SortQueryParams`: Parameter strings sorted and appended without spacing.
*   `JSONBody`: Minified stringified body sorted keys with zero whitespace.

---

## ⚠️ Disclaimer

This algorithmic trading bot is presented strictly for educational, informational, and research purposes. Algorithmic trading and cryptocurrency perpetuates futures carry a high degree of financial risk, leverage exposure, and volatility. 

Use with real capital entirely at your own discretion and risk. The contributors of this project accept no responsibility for direct or indirect losses occurring from the deployment of this codebase. Always test your strategies comprehensively before launching into production.

---
---

# Bot de Trading Algorítmico de Futuros Perpetuos - Bitunix [Español]

🌐 **Language / Idioma**: [🇺🇸 Read in English](#bitunix-perpetual-futures-algorithmic-trading-bot)

Un sistema de trading algorítmico avanzado, modular, robusto y automatizado para operar futuros perpetuos con margen en USDT en el exchange **Bitunix** utilizando Python.

Construido bajo una arquitectura profesional de software, este proyecto resuelve de manera completa el firmado criptográfico mediante un motor de firma doble SHA-256 acorde a las directrices de OpenAPI oficiales. Cuenta con descubrimiento dinámico de estrategias en tiempo real, cálculos de indicadores cuantitativos (vía Pandas) y un bucle determinista de ejecución en vivo enfocado en la generación masiva de volumen.

---

## 🚀 Características Principales

*   **Motor de Firma Seguro**: Implementación matemática del firmado criptográfico HMAC de doble etapa SHA-256 requerido por Bitunix Futures, eliminando fallos de autenticidad y cabeceras en producción.
*   **Carga Dinámica de Estrategias**: Las estrategias se auto-descubren, validan e inicializan en tiempo real desde la carpeta `strategies/` sin necesidad de alterar el código del orquestador principal.
*   **Estrategia de Volumen Integrada**:
    *   `MACDEMAGridStrategy`: Estrategia altamente agresiva de MACD corriendo bajo velas rápidas de **1 minuto (1m)** diseñada para capturar cada movimiento o giro y generar el **máximo volumen posible**. Incluye grilla secuencial de 10 niveles progresivos para tomas de ganancias dinámicas.
*   **Operativa Real en Vivo**: Manejo autónomo de consultas de KLines, revisiones de posiciones físicas abiertas, cancelación y colocación de órdenes de compra/venta a mercado y límite.
*   **Log Profesional Concurrente**: Los estados y análisis se guardan tanto en consola con formatos profesionales de tiempos/procesos como en archivo físico persistente (`trading_bot.log`).
*   **Herramientas Auxiliares**: Secuencias de comandos como `cancel_orders.py` diseñadas para detener e invalidar de forma inmediata cualquier posición o grilla limitadora expuesta.

---

## 📂 Estructura del Proyecto

```text
.
├── .env                              # Archivo seguro de configuración de llaves de API (Ignorado por Git)
├── .env.example                      # Plantilla de configuración inicial lista para duplicar
├── requirements.txt                  # Requerimientos y dependencias de librerías del bot
│
├── bitunix_client.py                 # Cliente API REST personalizado (métodos HTTP y generación de firma doble SHA-256)
├── run_bot.py                        # Orquestador Principal: valida balances, detecta estrategias y ejecuta el bucle de ticks
├── cancel_orders.py                  # Script de utilidad rápida para cancelar todas las posiciones/órdenes abiertas
│
└── strategies/                       # Directorio modular que almacena las lógicas de operativa cuántica
    ├── __init__.py                   # Define el contrato e interfaz de la clase abstracta BaseStrategy
    └── macd_ema_grid_strategy.py     # Estrategia: Máximo Volumen MACD + Grilla de TP en 1m para SOLUSDT
```

---

## ⚡ Lógica de la Estrategia Activa

### `MACDEMAGridStrategy` (Máximo Volumen MACD + Grilla de TP)
Trabaja sobre el gráfico rápido de **1 minuto (1m)** optimizado para Solana (`SOLUSDT`) con el objetivo explícito de **generar la mayor cantidad de volumen posible**:
*   **Señal de Velocidad Absoluta**:
    *   Detecta al instante las micro-tendencias del mercado buscando los cruces de la línea `MACD` con su exponencial de señal (`Signal Line`) en el intervalo dinámico de **1m**.
    *   Se prescinde del filtro estrictamente conservador de volumen promedio a fin de estar dentro del mercado constantemente en cada giro o vaivén de precios, maximizando la rotación del capital y la facturación de volumen comercial.
*   **Distribución del Take Profit en Grilla**:
    *   Para optimizar la salida, calcula la **Variación Porcentual Promedio (AvgVar)** de los últimos 200 períodos.
    *   Inmediatamente tras abrir posición a mercado, coloca de manera automatizada hasta **10 órdenes límite distribuidas (grilla)** a diferentes niveles progresivos para capturar ganancias parciales conforme avanza el precio favor de la operativa.

---

## 📝 Instalación y Configuración

### 1. Clonar el repositorio y descargar librerías
Asegúrate de contar con Python 3.10 o superior (Verificado de manera estable en Python 3.14).
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

### 2. Archivo del Entorno Seguro (`.env`)
Duplica la plantilla del archivo `.env.example`:
```bash
cp .env.example .env
```
Abre el archivo `.env` recién creado y proporciona tus claves autorizadas de Bitunix:
```env
BITUNIX_API_KEY=tu_api_key_aqui
BITUNIX_SECRET_KEY=tu_secret_key_aqui

# Tamaño de Solana a comprar/vender en cada señal operativa (por ejemplo, 1 SOL)
TRADING_QTY_SOL=1
```

### 3. Lanzar Bot en Producción

Inicia el orquestador principal que entrará al bucle recursivo de mercado:
```bash
python3 run_bot.py
```

Si deseas cancelar de manera inmediata tus órdenes programadas o la grilla del bot en `SOLUSDT`:
```bash
python3 cancel_orders.py
```

---

## 🛠️ Cómo Desarrollar tus Propias Estrategias

Agregar nuevas pautas de trading es sumamente sencillo gracias a la modularidad dinámica implementada:

1.  Crea un nuevo archivo Python en la carpeta `strategies/` (ej. `strategies/cruce_rsi.py`).
2.  Define una clase dentro que herede de `BaseStrategy` (disponible en `strategies/__init__.py`).
3.  Escribe el comportamiento de inicialización en `on_init()` y el escaneo de velas en `on_tick()`.

```python
import pandas as pd
from strategies import BaseStrategy

class MiEstrategiaDeIndicadores(BaseStrategy):
    def on_init(self):
        self.symbol = "ETHUSDT"
        self.logger.info(f"¡Estrategia activada en tiempo real para {self.symbol}!")

    def on_tick(self):
        # 1. Obtener velas del exchange de manera limpia
        respuesta = self.client.get_kline(self.symbol, "15m", limit=100)
        if respuesta.get("code") == 0 and respuesta.get("data"):
            velas = respuesta["data"]
            # 2. Calcular ecuaciones estadísticas con pandas NumPy
            # 3. Enviar ordenes según condiciones de compra/venta
            # self.client.place_order(self.symbol, "0.1", "BUY", "OPEN", "MARKET")
            pass
```

El cargador dinámico de `run_bot.py` la descubrirá, creará su instancia, mapeará sus requerimientos y la pondrá en el ciclo de ejecución en directo de forma automatizada.

---

## 🔒 Mecánica de Firma de Bitunix

La API de Bitunix en futuros perpetuos impone un sistema de autenticación asíncrono y ultra-seguro por firma. `bitunix_client.py` lo calcula de forma matemática nativa bajo el estándar oficial:

```text
Digest = SHA256(Nonce + Timestamp + APIKey + SortQueryParams + JSONBody)
Firma = SHA256(Digest + SecretKey)
```

*   `Nonce`: Clave UUID autogenerada v4 única e irrepetible para mitigar ataques de repetición.
*   `Timestamp`: Unix Epoch en milisegundos de la petición (márgenes de retraso mayores a 5 segundos de desincronización son rechazados por Bitunix).
*   `SortQueryParams`: Parámetros ordenados alfabéticamente codificados directamente sin espacios.
*   `JSONBody`: Cuerpo JSON comprimido sin espacios en blanco internos con ordenamiento de llaves por orden de ASCII.

---

## ⚠️ Advertencia Legal y Financiera

Este sistema algorítmico automatizado se comparte con fines estrictamente educativos, informativos y de demostración técnica. El trading automatizado y el apalancamiento en futuros perpetuos de criptomonedas conlleva un riesgo alto de pérdida financiera.

Cualquier uso del bot en producción con saldo real corre plenamente por cuenta y riesgo del operador. Los contribuyentes y desarrolladores del proyecto no asumen ningún tipo de responsabilidad por pérdidas directas o indirectas ocasionadas por las operaciones de este código. Pruebe a fondo su lógica en cuentas Demo o con mínimos niveles de exposición.
