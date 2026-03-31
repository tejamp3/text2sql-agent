# test_setup.py
from app.config import settings
from app.logger import get_logger

logger = get_logger("setup_test")

def test_setup():
    logger.info(f"App: {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"LLM Model: {settings.LLM_MODEL}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    print("\n Phase 1 Complete! All imports working correctly.")

if __name__ == "__main__":
    test_setup()