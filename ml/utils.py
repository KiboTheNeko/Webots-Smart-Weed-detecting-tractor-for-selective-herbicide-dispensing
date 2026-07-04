"""Minimal logging utilities for ML pipeline."""
import logging
import os
from pathlib import Path
from datetime import datetime


def setup_logger(name: str, log_dir: str = "logs", log_file: str = "dataset.log") -> logging.Logger:
    """Setup a logger that writes to file and console.
    
    Args:
        name: Logger name (typically __name__)
        log_dir: Directory for log files (default: "logs")
        log_file: Log filename (default: "dataset.log")
        
    Returns:
        Configured logger instance
    """
    # Ensure log directory exists
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    
    log_path = Path(log_dir) / log_file
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # File handler
    file_handler = logging.FileHandler(log_path, mode="a")
    file_handler.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Format: timestamp [LEVEL] message
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_info(logger: logging.Logger, message: str) -> None:
    """Log an info message."""
    logger.info(message)


def log_error(logger: logging.Logger, message: str, exc_info: bool = False) -> None:
    """Log an error message."""
    logger.error(message, exc_info=exc_info)


def log_warning(logger: logging.Logger, message: str) -> None:
    """Log a warning message."""
    logger.warning(message)
