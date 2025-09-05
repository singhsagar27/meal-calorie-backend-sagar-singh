"""
Simple logging configuration for the application
"""
import logging
import sys
from app.core.config import settings


def setup_logging():
    """Setup basic logging configuration"""
    # Create logs directory if it doesn't exist
    import os
    os.makedirs("logs", exist_ok=True)
    
    # Configure logging
    log_level = logging.DEBUG if settings.DEBUG else logging.INFO
    
    # Basic formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # File handler
    file_handler = logging.FileHandler('logs/app.log')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    # Configure specific loggers
    logging.getLogger("app").setLevel(log_level)
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info("Logging configuration initialized")


class RequestLogger:
    """Simple request logger for FastAPI"""
    
    def __init__(self):
        self.logger = logging.getLogger("app.request")
    
    def log_request(self, method: str, path: str, status_code: int, 
                   response_time: float, user_id: str = None):
        """Log HTTP request details"""
        self.logger.info(
            f"{method} {path} | Status: {status_code} | "
            f"Time: {response_time:.3f}s | User: {user_id or 'Anonymous'}"
        )
    
    def log_error(self, method: str, path: str, error: str, user_id: str = None):
        """Log request errors"""
        self.logger.error(
            f"Error: {method} {path} | {error} | User: {user_id or 'Anonymous'}"
        )


# Global request logger instance
request_logger = RequestLogger()