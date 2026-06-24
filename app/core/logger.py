"""
app/core/logger.py
Setup loguru logger dengan output ke console dan file.
"""
import sys
import os
from loguru import logger
from app.core.config import get_settings


def setup_logger():
    settings = get_settings()

    # Hapus default handler
    logger.remove()

    # Format log
    fmt = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    # Console handler
    logger.add(
        sys.stdout,
        format=fmt,
        level=settings.LOG_LEVEL,
        colorize=True,
    )

    # File handler
    log_dir = os.path.dirname(settings.LOG_FILE)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    logger.add(
        settings.LOG_FILE,
        format=fmt,
        level=settings.LOG_LEVEL,
        rotation="10 MB",
        retention="30 days",
        compression="zip",
        encoding="utf-8",
    )

    return logger
