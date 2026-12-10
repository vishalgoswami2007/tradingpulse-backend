# app/tasks/scan_market.py

from celery import Celery
from app.core.config import settings
from app.services.scanner_engine import scan_all_watchlists
import logging

logger = logging.getLogger(__name__)

# Celery app
celery_app = Celery(
    "tradingpulse",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)


@celery_app.task
def scan_market_task():
    """Celery task to scan market"""
    logger.info("Starting market scan...")
    scan_all_watchlists()
    logger.info("Market scan complete")


# Schedule: Har 60 seconds
celery_app.conf.beat_schedule = {
    "scan-every-60-seconds": {
        "task": "app.tasks.scan_market.scan_market_task",
        "schedule": 60.0,
    },
}