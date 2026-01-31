import logging
import sys
from pathlib import Path

def setup_logger(name: str = "ark_tracker", level: int = logging.INFO) -> logging.Logger:
    """
    Sets up a logger with console and file handlers.
    
    Args:
        name: Name of the logger
        level: Logging level
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Prevent adding handlers multiple times
    if logger.handlers:
        return logger
        
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (optional, logs to current dir for now)
    try:
        file_handler = logging.FileHandler("ark_tracker.log")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Could not create file handler: {e}")
        
    return logger

logger = setup_logger()
