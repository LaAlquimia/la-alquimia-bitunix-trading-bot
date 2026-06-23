import logging
import os
import sys

from dotenv import load_dotenv

from bitunix_client import BitunixFuturesClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("CancelOrders")


def main():
    logger.info("=== CANCELADOR DE ORDENES ===")

    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        logger.error("No se encontro el archivo .env")
        sys.exit(1)

    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("BITUNIX_API_KEY")
    secret_key = os.getenv("BITUNIX_SECRET_KEY")

    if not api_key or not secret_key or "tu_api_key_aqui" in api_key:
        logger.error("Credenciales invalidas en .env")
        sys.exit(1)

    client = BitunixFuturesClient(api_key=api_key, secret_key=secret_key)
    logger.info("Cliente API inicializado.")

    res = client.cancel_all_orders()
    if res.get("code") == 0:
        data = res.get("data", {})
        success = data.get("successList", [])
        failure = data.get("failureList", [])
        logger.info(f"Ordenes canceladas: {len(success)}")
        if failure:
            logger.warning(f"Errores: {failure}")
    else:
        logger.error(f"Error cancelando ordenes: {res.get('msg')}")

    logger.info("=== PROCESO COMPLETADO ===")


if __name__ == "__main__":
    main()
