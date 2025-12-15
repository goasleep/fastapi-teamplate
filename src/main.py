from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .router import router
from .config import get_settings
from .logger import setup_logging, LoggingMiddleware, BusinessLoggingMiddleware
from .logger import get_logger


# 获取配置
settings = get_settings()

# 设置日志系统
setup_logging()

logger = get_logger(__name__)

app = FastAPI(
    title="Micro Backend API",
    description="微应用网关后端服务 - [日志使用指南](../docs/logging-guide.md)",
    version=settings.app_version,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    debug=settings.debug,
)

# 添加日志中间件
app.add_middleware(LoggingMiddleware)
app.add_middleware(BusinessLoggingMiddleware)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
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
        "docs": settings.docs_url,
        "version": settings.app_version,
    }


if __name__ == "__main__":
    import uvicorn

    logger.info(
        "Starting server",
        host=settings.host,
        port=settings.port,
        environment=settings.environment,
        event_type="server_start",
    )

    uvicorn.run(app, host=settings.host, port=settings.port)
