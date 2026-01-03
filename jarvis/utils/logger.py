"""
Logging utility for Jarvis.
Provides structured logging with file and console output.
"""

import sys
from pathlib import Path
from loguru import logger

from jarvis.core.config import settings


def setup_logger(
    log_file: Path = None,
    log_level: str = None,
    rotation: str = "10 MB",
    retention: str = "1 month"
):
    """
    Setup Jarvis logger with file and console output.

    Args:
        log_file: Log file path (default from settings)
        log_level: Log level (default from settings)
        rotation: Log rotation size
        retention: Log retention period
    """
    log_file = log_file or settings.log_file
    log_level = log_level or settings.log_level

    # Ensure log directory exists
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Remove default logger
    logger.remove()

    # Add console logger
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=log_level,
        colorize=True
    )

    # Add file logger
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=log_level,
        rotation=rotation,
        retention=retention,
        compression="zip"
    )

    logger.info(f"Logger initialized - Level: {log_level}, File: {log_file}")
    return logger
