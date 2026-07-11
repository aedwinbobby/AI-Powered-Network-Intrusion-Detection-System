"""
Structured logging setup using loguru.
Provides consistent logging across the entire application.
"""

import sys

from loguru import logger

# Remove default handler
logger.remove()

# Console handler with colored output
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO",
    colorize=True,
)

# File handler for persistent logs
logger.add(
    "logs/nids_{time:YYYY-MM-DD}.log",
    rotation="10 MB",
    retention="30 days",
    compression="zip",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG",
)


def get_logger(name: str):
    """Get a named logger instance."""
    return logger.bind(name=name)
