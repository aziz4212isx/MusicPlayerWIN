import logging
import os
import sys
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path
from typing import Optional
import functools
import time

try:
    import colorlog
    HAS_COLORLOG = True
except ImportError:
    HAS_COLORLOG = False


class AppLogger:
    """
    Centralized logging system untuk aplikasi
    
    Singleton pattern untuk ensure hanya satu logger instance.
    
    Usage:
        from src.utils.logger import get_logger
        
        logger = get_logger(__name__)
        logger.info("Application started")
        logger.error("Error occurred", exc_info=True)
    """
    
    _instance: Optional['AppLogger'] = None
    _initialized: bool = False
    
    # Log levels
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR
    CRITICAL = logging.CRITICAL
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not AppLogger._initialized:
            self.log_dir = self.get_log_directory()
            self.setup_logging()
            AppLogger._initialized = True
    
    def get_log_directory(self) -> Path:
        """
        Determine log directory berdasarkan OS dan mode (dev/prod)
        
        Returns:
            Path to log directory
        """
        # Check if running from source (development) or frozen (production)
        if getattr(sys, 'frozen', False):
            # Running as compiled executable (production)
            if sys.platform == "win32":
                base = os.getenv("APPDATA")
            elif sys.platform == "darwin":
                base = os.path.expanduser("~/Library/Application Support")
            else:
                base = os.path.expanduser("~/.config")
            
            log_dir = Path(base) / "AudioPlayer" / "logs"
        else:
            # Running from source (development)
            # Assuming src/utils/logger.py -> src/utils -> src -> root
            log_dir = Path(__file__).parent.parent.parent / "logs"
        
        # Create directory if doesn't exist
        log_dir.mkdir(parents=True, exist_ok=True)
        
        return log_dir
    
    def setup_logging(self):
        """Setup all logging handlers dan formatters"""
        
        # Get root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] [%(name)s:%(funcName)s:%(lineno)d] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        simple_formatter = logging.Formatter(
            '[%(levelname)s] %(message)s'
        )
        
        # Console Handler (with colors if available)
        if HAS_COLORLOG:
            console_formatter = colorlog.ColoredFormatter(
                '%(log_color)s[%(levelname)s]%(reset)s %(message)s',
                log_colors={
                    'DEBUG': 'cyan',
                    'INFO': 'green',
                    'WARNING': 'yellow',
                    'ERROR': 'red',
                    'CRITICAL': 'red,bg_white',
                }
            )
        else:
            console_formatter = simple_formatter
        
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # File Handler - All logs
        app_log_file = self.log_dir / "app.log"
        file_handler = RotatingFileHandler(
            app_log_file,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(file_handler)
        
        # Error Handler - Only ERROR and CRITICAL
        error_log_file = self.log_dir / "error.log"
        error_handler = RotatingFileHandler(
            error_log_file,
            maxBytes=5*1024*1024,  # 5MB
            backupCount=5,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        root_logger.addHandler(error_handler)
        
        # Log startup message
        logger = logging.getLogger(__name__)
        logger.info(f"Logging system initialized. Log directory: {self.log_dir}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """
        Get logger instance untuk module tertentu
        
        Args:
            name: Logger name (usually __name__)
        
        Returns:
            Logger instance
        """
        return logging.getLogger(name)


# Module-level functions for easy access

def get_logger(name: str = __name__) -> logging.Logger:
    """
    Get logger instance - main entry point
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("Hello, World!")
    """
    app_logger = AppLogger()
    return app_logger.get_logger(name)


class LogContext:
    """
    Context manager untuk logging sections dengan automatic entry/exit logging
    
    Example:
        >>> with LogContext("Database Operation"):
        ...     # do database operations
        ...     pass
        [INFO] Entering: Database Operation
        [INFO] Exiting: Database Operation (took 0.5s)
    """
    
    def __init__(self, context_name: str, logger: Optional[logging.Logger] = None):
        self.context_name = context_name
        self.logger = logger or get_logger(__name__)
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        self.logger.info(f"Entering: {self.context_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        elapsed = time.time() - self.start_time
        if exc_type is None:
            self.logger.info(f"Exiting: {self.context_name} (took {elapsed:.2f}s)")
        else:
            self.logger.error(
                f"Error in {self.context_name} after {elapsed:.2f}s: {exc_val}",
                exc_info=True
            )
        return False


def log_execution_time(func):
    """
    Decorator untuk log execution time dari fungsi
    
    Example:
        >>> @log_execution_time
        ... def slow_function():
        ...     time.sleep(1)
        >>> slow_function()
        [INFO] slow_function took 1.00s
    """
    logger = get_logger(func.__module__)
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        logger.debug(f"Starting {func.__name__}")
        
        try:
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.info(f"{func.__name__} completed in {elapsed:.2f}s")
            return result
        except Exception as e:
            elapsed = time.time() - start_time
            logger.error(
                f"{func.__name__} failed after {elapsed:.2f}s: {str(e)}",
                exc_info=True
            )
            raise
    
    return wrapper


def set_log_level(level: int):
    """
    Set log level globally
    
    Args:
        level: Log level (logging.DEBUG, logging.INFO, etc.)
    """
    logging.getLogger().setLevel(level)


# Initialize logger on import
_app_logger = AppLogger()
