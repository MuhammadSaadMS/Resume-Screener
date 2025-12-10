"""
Main package initialization
"""
__version__ = "1.0.0"
__author__ = "Resume Screener Team"
__description__ = "AI-Powered Resume Screener with MLOps"

# Import key components for easy access
from config import config
from utils import setup_logger

# Setup default logger
setup_logger()

__all__ = ['config', 'setup_logger']
