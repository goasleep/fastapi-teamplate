"""
日志配置模块
"""
import os
from typing import Dict, Any
from enum import Enum


class LogLevel(str, Enum):
    """日志级别枚举"""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogFormat(str, Enum):
    """日志格式枚举"""

    CONSOLE = "console"
    JSON = "json"


class LoggingConfig:
    """日志配置类"""

    def __init__(self):
        # 从环境变量获取配置，提供默认值
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.log_level = LogLevel(os.getenv("LOG_LEVEL", "INFO"))
        self.log_format = LogFormat(os.getenv("LOG_FORMAT", "console"))
        self.service_name = os.getenv("SERVICE_NAME", "micro-backend")
        self.service_version = os.getenv("SERVICE_VERSION", "0.1.0")

        # 日志文件配置
        self.log_file_path = os.getenv("LOG_FILE_PATH", None)
        self.log_file_max_size = int(os.getenv("LOG_FILE_MAX_SIZE", "10485760"))  # 10MB
        self.log_file_backup_count = int(os.getenv("LOG_FILE_BACKUP_COUNT", "5"))

        # 控制台日志配置
        self.console_colors = os.getenv("LOG_CONSOLE_COLORS", "true").lower() == "true"

        # 上下文字段配置
        self.include_request_id = (
            os.getenv("LOG_INCLUDE_REQUEST_ID", "true").lower() == "true"
        )
        self.include_user_context = (
            os.getenv("LOG_INCLUDE_USER_CONTEXT", "true").lower() == "true"
        )
        self.include_performance_metrics = (
            os.getenv("LOG_INCLUDE_PERFORMANCE_METRICS", "true").lower() == "true"
        )

    def get_logging_config(self) -> Dict[str, Any]:
        """获取完整的日志配置字典"""
        return {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "console": {
                    "()": "src.logger.formatters.ConsoleFormatter",
                },
                "json": {
                    "()": "src.logger.formatters.JsonFormatter",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "level": self.log_level.value,
                    "formatter": "console"
                    if self.log_format == LogFormat.CONSOLE
                    else "json",
                    "stream": "ext://sys.stdout",
                },
            },
            "loggers": {
                "": {  # root logger
                    "level": self.log_level.value,
                    "handlers": ["console"],
                },
                "src": {
                    "level": self.log_level.value,
                    "handlers": ["console"],
                    "propagate": False,
                },
                "uvicorn": {
                    "level": "INFO",
                    "handlers": ["console"],
                    "propagate": False,
                },
                "uvicorn.access": {
                    "level": "INFO",
                    "handlers": ["console"],
                    "propagate": False,
                },
                "fastapi": {
                    "level": "INFO",
                    "handlers": ["console"],
                    "propagate": False,
                },
            },
        }

    def add_file_handler(self, config: Dict[str, Any]) -> None:
        """添加文件处理器到配置中"""
        if self.log_file_path:
            config["handlers"]["file"] = {
                "class": "logging.handlers.RotatingFileHandler",
                "level": self.log_level.value,
                "formatter": "json",
                "filename": self.log_file_path,
                "maxBytes": self.log_file_max_size,
                "backupCount": self.log_file_backup_count,
                "encoding": "utf8",
            }

            # 为所有logger添加文件处理器
            for logger_config in config["loggers"].values():
                if "file" not in logger_config["handlers"]:
                    logger_config["handlers"].append("file")


# 全局日志配置实例
logging_config = LoggingConfig()
