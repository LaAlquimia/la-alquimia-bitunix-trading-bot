import importlib
import logging
import os
import sys
import time

from dotenv import load_dotenv

from bitunix_client import BitunixFuturesClient

# Configurar el Logger de la Consola con Formato Profesional
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(threadName)s) %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("trading_bot.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("BotTraderBitunix")


def load_strategies_from_folder(client, logger):
    """
    Carga de forma dinámica las estrategias ubicadas dentro de la carpeta 'strategies'.
    """
    loaded_strategies = []
    strategies_dir = os.path.join(os.path.dirname(__file__), "strategies")

    # Crear carpeta de estrategias si por algún motivo no existe
    if not os.path.exists(strategies_dir):
        os.makedirs(strategies_dir)
        logger.info("Creada la carpeta 'strategies' vacía.")
        return loaded_strategies

    for file_name in os.listdir(strategies_dir):
        if file_name.endswith(".py") and file_name != "__init__.py":
            module_name = f"strategies.{file_name[:-3]}"
            try:
                # Importar dinámicamente el módulo
                module = importlib.import_module(module_name)
                # Buscar clases heredadas de BaseStrategy dentro del módulo
                for item_name in dir(module):
                    item = getattr(module, item_name)
                    if (
                        isinstance(item, type)
                        and item.__name__ != "BaseStrategy"
                        and issubclass(
                            item,
                            getattr(
                                importlib.import_module("strategies"), "BaseStrategy"
                            ),
                        )
                    ):
                        strategy_instance = item(client, logger)
                        loaded_strategies.append(strategy_instance)
                        logger.info(
                            f"Estrategia cargada con éxito: {item_name} de {module_name}"
                        )
            except Exception as e:
                logger.error(f"Error cargando estrategia desde {module_name}: {str(e)}")

    return loaded_strategies


def main():
    logger.info("==========================================================")
    logger.info("      INICIANDO BOT TRADER DE FUTUROS PARA BITUNIX         ")
    logger.info("==========================================================")

    # 1. Cargar Variables de Entorno del archivo .env
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        logger.error(
            "No se encontró el archivo '.env'. Por favor crea un archivo '.env' basado en '.env.example' e ingresa tus credenciales."
        )
        sys.exit(1)

    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("BITUNIX_API_KEY")
    secret_key = os.getenv("BITUNIX_SECRET_KEY")

    if not api_key or not secret_key or "tu_api_key_aqui" in api_key:
        logger.error(
            "Credenciales inválidas o incompletas en '.env'. Por favor configura 'BITUNIX_API_KEY' y 'BITUNIX_SECRET_KEY'."
        )
        sys.exit(1)

    logger.info("Variables de entorno cargadas con éxito.")

    # 2. Inicializar Cliente API de Futuros de Bitunix
    client = BitunixFuturesClient(api_key=api_key, secret_key=secret_key)
    logger.info("Cliente API de Bitunix inicializado de forma correcta.")

    # 3. Validación inicial del Balance de la Cuenta
    logger.info("Validando saldos de la cuenta de futuros perpetuos...")
    # Por defecto, el margen principal en Bitunix Futures es en USDT
    balance_res = client.get_account_balance("USDT")

    if balance_res.get("code") == 0:
        balance_data = balance_res.get("data", {})
        logger.info(
            f"Balance validado de forma exitosa. Respuesta de la API: {balance_data}"
        )
    else:
        logger.warning(
            f"No fue posible validar el balance inicial con la API: {balance_res.get('msg')} (Código: {balance_res.get('code')})"
        )
        logger.warning("El bot continuará con la ejecución en modo pasivo/validación.")

    # 4. Cargar dinámicamente las estrategias instaladas en su respectiva carpeta
    strategies = load_strategies_from_folder(client, logger)
    if not strategies:
        logger.warning(
            "No se encontraron estrategias válidas cargadas en la carpeta 'strategies'."
        )
    else:
        logger.info(f"Se cargaron un total de {len(strategies)} estrategias activas.")

    # Inicializar cada estrategia
    for strategy in strategies:
        try:
            strategy.on_init()
        except Exception as e:
            logger.error(f"Error inicializando estrategia '{strategy.name}': {str(e)}")

    # 5. Bucle Principal de Ejecución / Tick Loop
    logger.info("Entrando en el loop principal de trading (Ticks cada 10 segundos)...")
    try:
        while True:
            logger.debug("Nuevo tick de trading iniciando...")

            # Ejecutar 'on_tick' de cada estrategia activa
            for strategy in strategies:
                try:
                    strategy.on_tick()
                except Exception as e:
                    logger.error(
                        f"Excepción ocurrida al ejecutar 'on_tick' en '{strategy.name}': {str(e)}"
                    )

            time.sleep(10)  # Intervalo del tick (configurable)
    except KeyboardInterrupt:
        logger.info("Ejecución detenida por solicitud del usuario (KeyboardInterrupt).")
    except Exception as e:
        logger.critical(f"Excepción fatal ocurrida en el bucle principal: {str(e)}")
    finally:
        logger.info("Bot Trader de Bitunix finalizado. Limpiando recursos.")


if __name__ == "__main__":
    main()
