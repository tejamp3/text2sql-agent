# app/main.py
from fastapi import FastAPI
from app.api.routes import router
from app.db.connection import init_db
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title       = settings.APP_NAME,
    version     = settings.APP_VERSION,
    description = "Natural language to SQL query agent"
)

app.include_router(router, prefix="/api/v1")

@app.on_event("startup")
def startup():
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    init_db()
    logger.info("API ready.")