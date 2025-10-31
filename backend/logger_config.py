"""
Logging configuration for the application.
"""
import logging
import sys
from pathlib import Path
from config import settings

def setup_logging() -> logging.Logger:
    """
    Set up application logging.
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("html_search_api")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    return logger


# Initialize logger
logger = setup_logging()

