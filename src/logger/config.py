"""
日志配置模块
从 src.config 导入配置，不再直接读取环境变量
"""
from enum import Enum
from typing import Any

from src.config import get_settings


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
    """日志配置类 - 使用中央配置"""

    def __init__(self, app_settings: Any | None = None):
        # 使用传入的配置或全局配置
        self.app_settings = app_settings or get_settings()

        # 从中央配置获取日志相关设置
        self.environment = self.app_settings.environment
        self.log_level = LogLevel(self.app_settings.logging.level)
        self.log_format = LogFormat(self.app_settings.logging.format)
        self.service_name = self.app_settings.app_name
        self.service_version = self.app_settings.app_version

        # 日志文件配置
        self.log_file_path = self.app_settings.logging.file_path
        self.log_file_max_size = self.app_settings.logging.file_max_size
        self.log_file_backup_count = self.app_settings.logging.file_backup_count

        # 控制台日志配置
        self.console_colors = self.app_settings.logging.console_colors

        # 上下文字段配置
        self.include_request_id = True
        self.include_user_context = True
        self.include_performance_metrics = True

    def get_logging_config(self) -> dict[str, Any]:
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

    def add_file_handler(self, config: dict[str, Any]) -> None:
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


# 全局日志配置实例 - 使用中央配置
logging_config = LoggingConfig()
