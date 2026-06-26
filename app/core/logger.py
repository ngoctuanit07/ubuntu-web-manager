"""Hệ thống Logging tập trung sử dụng Loguru."""
import sys
from loguru import logger
from app.core.config import AppConfig

class AppLogger:
    def __init__(self, config: AppConfig):
        self.config = config
        self._setup()

    def _setup(self):
        logger.remove()
        log_level = "DEBUG" if self.config.debug else "INFO"

        # Log ra Terminal
        logger.add(
            sys.stderr,
            level=log_level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"
        )

        # Log ra File với khả năng xoay vòng (Rotation)
        log_file = self.config.logs_dir / "uwm_{time:YYYY-MM-DD}.log"
        logger.add(
            log_file,
            rotation="10 MB",
            retention="14 days",
            level="DEBUG",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
        )

    def get_logger(self):
        return logger