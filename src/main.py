from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .router import router
from .config import app_config
from .logger import setup_logging, LoggingMiddleware, BusinessLoggingMiddleware
from .logger import get_logger


# 设置日志系统
setup_logging(
    environment=app_config.environment,
    log_level=app_config.log_level,
    log_format=app_config.log_format,
    service_name=app_config.app_name,
    service_version=app_config.app_version,
)

logger = get_logger(__name__)

app = FastAPI(
    title="Micro Backend API",
    description="微应用网关后端服务 - [日志使用指南](../docs/logging-guide.md)",
    version=app_config.app_version,
    docs_url=app_config.docs_url,
    redoc_url=app_config.redoc_url,
    debug=app_config.debug,
)

# 添加日志中间件
app.add_middleware(LoggingMiddleware)
app.add_middleware(BusinessLoggingMiddleware)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_config.cors_origins,
    allow_credentials=app_config.cors_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由
app.include_router(router)


@app.get("/")
async def root():
    """根路径"""
    logger.info("Root endpoint accessed", event_type="api_call")
    return {
        "message": "Micro Backend API is running",
        "docs": app_config.docs_url,
        "version": app_config.app_version,
    }


if __name__ == "__main__":
    import uvicorn

    logger.info(
        "Starting server",
        host=app_config.host,
        port=app_config.port,
        environment=app_config.environment,
        event_type="server_start",
    )

    uvicorn.run(app, host=app_config.host, port=app_config.port)
