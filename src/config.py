"""
应用配置模块
使用 pydantic-settings 进行配置管理，支持模块化组合配置
"""
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class LoggingSettings(BaseSettings):
    """日志配置模块"""

    model_config = SettingsConfigDict(
        env_prefix="LOG__",  # 使用 LOG__ 作为环境变量前缀
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    level: str = Field(default="INFO", description="日志级别")
    format: str = Field(default="console", description="日志格式")
    file_path: str | None = Field(default=None, description="日志文件路径")
    file_max_size: int = Field(default=10485760, description="日志文件最大大小（字节）")
    file_backup_count: int = Field(default=5, description="日志文件备份数量")
    console_colors: bool = Field(default=True, description="是否启用控制台颜色")

    @field_validator("level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """验证日志级别"""
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed_levels:
            raise ValueError(f"Log level must be one of: {allowed_levels}")
        return v.upper()

    @field_validator("format")
    @classmethod
    def validate_log_format(cls, v: str) -> str:
        """验证日志格式"""
        allowed_formats = ["console", "json"]
        if v.lower() not in allowed_formats:
            raise ValueError(f"Log format must be one of: {allowed_formats}")
        return v.lower()


class ServerSettings(BaseSettings):
    """服务器配置模块"""

    model_config = SettingsConfigDict(
        env_prefix="SERVER__",  # 使用 SERVER__ 作为环境变量前缀
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    host: str = Field(default="127.0.0.1", description="服务器主机地址")
    port: int = Field(default=8000, description="服务器端口")

    @field_validator("port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        """验证端口号"""
        if not 1 <= v <= 65535:
            raise ValueError("Port must be between 1 and 65535")
        return v


class CORSSettings(BaseSettings):
    """CORS配置模块"""

    model_config = SettingsConfigDict(
        env_prefix="CORS__",  # 使用 CORS__ 作为环境变量前缀
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    origins: list[str] = Field(default=["*"], description="CORS允许的源")
    allow_credentials: bool = Field(default=True, description="是否允许CORS凭据")

    @field_validator("origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        """解析CORS origins"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v


class APISettings(BaseSettings):
    """API配置模块"""

    model_config = SettingsConfigDict(
        env_prefix="API__",  # 使用 API__ 作为环境变量前缀
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    docs_url: str = Field(default="/docs", description="API文档URL")
    redoc_url: str = Field(default="/redoc", description="ReDoc文档URL")


class Settings(BaseSettings):
    """主配置类 - 组合所有模块配置"""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # 应用基础配置（无前缀）
    app_name: str = Field(default="micro-backend", description="应用名称")
    app_version: str = Field(default="0.1.0", description="应用版本")
    environment: str = Field(default="development", description="运行环境")

    # 嵌套配置模块
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    server: ServerSettings = Field(default_factory=ServerSettings)
    cors: CORSSettings = Field(default_factory=CORSSettings)
    api: APISettings = Field(default_factory=APISettings)

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """验证环境变量"""
        allowed_environments = ["development", "testing", "staging", "production"]
        if v.lower() not in allowed_environments:
            raise ValueError(f"Environment must be one of: {allowed_environments}")
        return v.lower()

    @property
    def debug(self) -> bool:
        """是否为调试模式"""
        return self.environment == "development"

    # 为了向后兼容，提供一些便捷属性
    @property
    def host(self) -> str:
        """服务器主机地址"""
        return self.server.host

    @property
    def port(self) -> int:
        """服务器端口"""
        return self.server.port

    @property
    def log_level(self) -> str:
        """日志级别"""
        return self.logging.level

    @property
    def log_format(self) -> str:
        """日志格式"""
        return self.logging.format

    @property
    def log_file_path(self) -> str | None:
        """日志文件路径"""
        return self.logging.file_path

    @property
    def cors_origins(self) -> list[str]:
        """CORS允许的源"""
        return self.cors.origins

    @property
    def cors_allow_credentials(self) -> bool:
        """是否允许CORS凭据"""
        return self.cors.allow_credentials

    @property
    def docs_url(self) -> str:
        """API文档URL"""
        return self.api.docs_url

    @property
    def redoc_url(self) -> str:
        """ReDoc文档URL"""
        return self.api.redoc_url


# 全局配置实例 - 作为默认配置
_default_settings = Settings()


def get_settings() -> Settings:
    return _default_settings


def create_settings(**kwargs) -> Settings:
    return Settings(**kwargs)
