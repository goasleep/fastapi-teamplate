"""
应用配置模块
"""
import os


# 应用基础配置
class AppConfig:
    """应用配置类"""

    def __init__(self):
        self.app_name = "micro-backend"
        self.app_version = "0.1.0"
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.debug = self.environment == "development"

        # 服务器配置
        self.host = os.getenv("HOST", "127.0.0.1")
        self.port = int(os.getenv("PORT", "8000"))

        # CORS配置
        self.cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")
        self.cors_allow_credentials = (
            os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true"
        )

        # 日志配置
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.log_format = os.getenv("LOG_FORMAT", "console")
        self.log_file_path = os.getenv("LOG_FILE_PATH")

        # API配置
        self.api_prefix = "/api/v1"
        self.docs_url = "/docs"
        self.redoc_url = "/redoc"

        # 业务配置
        self.max_request_size = int(os.getenv("MAX_REQUEST_SIZE", "10485760"))  # 10MB
        self.request_timeout = int(os.getenv("REQUEST_TIMEOUT", "30"))  # 30秒


# 全局配置实例
app_config = AppConfig()
