"""
Logging utilities
"""
import sys
from pathlib import Path
from loguru import logger
import config.config as cfg


def setup_logger(log_file: str = None, level: str = None):
    """
    Setup logger with custom configuration
    
    Args:
        log_file: Path to log file (optional)
        level: Logging level (default from config)
    """
    # Remove default handler
    logger.remove()
    
    # Add console handler
    logger.add(
        sys.stderr,
        format=cfg.LOG_FORMAT,
        level=level or cfg.LOG_LEVEL,
        colorize=True
    )
    
    # Add file handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            log_file,
            format=cfg.LOG_FORMAT,
            level=level or cfg.LOG_LEVEL,
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )
    
    logger.info("Logger initialized")


def get_logger(name: str):
    """
    Get logger instance with name
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    return logger.bind(name=name)
