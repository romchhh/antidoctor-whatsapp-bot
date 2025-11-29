"""
Structured logging for the bot
"""
import logging
import os
from datetime import datetime
from pathlib import Path
from config import LOG_LEVEL, LOG_FILE

def setup_logging():
    """Setup logging configuration"""
    # Create logs directory if it doesn't exist
    log_path = Path(LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Configure log format
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Configure log level
    log_level = getattr(logging, LOG_LEVEL.upper(), logging.INFO)
    
    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
            logging.StreamHandler()  # Console
        ]
    )
    
    return logging.getLogger(__name__)

# Create global logger
logger = setup_logging()

def get_logger(name: str) -> logging.Logger:
    """Get logger for module"""
    return logging.getLogger(name)

