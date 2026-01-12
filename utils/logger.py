"""
Simple logger utility for Alice v0.1
"""

import logging
import sys
from pathlib import Path
import io

def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance"""
    
    # Create logger
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    logger.setLevel(logging.INFO)
    
    # Create console handler with UTF-8 encoding
    if sys.platform == "win32":
        # On Windows, use UTF-8 encoding explicitly
        console_handler = logging.StreamHandler(
            io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', newline='\n')
        )
    else:
        console_handler = logging.StreamHandler(sys.stdout)
    
    console_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Add file handler
    try:
        file_handler = logging.FileHandler(logs_dir / "alice.log", encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception:
        # If file logging fails, continue with console only
        pass
    
    return logger


def setup_logger(config: dict = None) -> logging.Logger:
    """Setup and return the main logger with configuration"""
    logger = logging.getLogger("Alice")
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Get config or use defaults
    if config is None:
        config = {}
    
    level = config.get('level', 'INFO')
    logger.setLevel(getattr(logging, level, logging.INFO))
    
    # Create console handler with UTF-8 encoding for Windows
    if sys.platform == "win32":
        # On Windows, use UTF-8 encoding explicitly
        console_handler = logging.StreamHandler(
            io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', newline='\n')
        )
    else:
        console_handler = logging.StreamHandler(sys.stdout)
    
    console_handler.setLevel(getattr(logging, level, logging.INFO))
    
    # Create formatter
    format_str = config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    formatter = logging.Formatter(format_str, datefmt='%H:%M:%S')
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    # Add file handler if configured
    log_file = config.get('file', 'logs/alice.log')
    if log_file:
        try:
            logs_dir = Path(log_file).parent
            logs_dir.mkdir(exist_ok=True, parents=True)
            
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception:
            # If file logging fails, continue with console only
            pass
    
    return logger
