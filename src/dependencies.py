"""
FastAPI依赖注入模块
"""
from typing import Optional, Dict, Any
from fastapi import Header, HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .logger import get_logger, update_request_context
from .schemas import CloudSpiRequest

logger = get_logger(__name__)
security = HTTPBearer(auto_error=False)


async def get_request_logger(
    request: Request,
    x_tt_logid: Optional[str] = Header(None, description="全链路traceId"),
    x_app_id: Optional[str] = Header(None, description="应用ID"),
    x_user_id: Optional[str] = Header(None, description="用户ID"),
    x_tenant_id: Optional[str] = Header(None, description="租户ID"),
):
    """
    获取带有请求上下文的日志记录器

    这个依赖会自动提取请求头中的上下文信息并设置到日志上下文中
    """
    # 更新请求上下文
    context = {}

    if x_tt_logid:
        context["trace_id"] = x_tt_logid
    if x_app_id:
        context["app_id"] = x_app_id
    if x_user_id:
        context["user_id"] = x_user_id
    if x_tenant_id:
        context["tenant_id"] = x_tenant_id

    # 添加请求信息
    context.update(
        {
            "method": request.method,
            "path": request.url.path,
            "query_params": dict(request.query_params),
            "client_ip": _get_client_ip(request),
        }
    )

    update_request_context(**context)

    return get_logger(__name__)


def _get_client_ip(request: Request) -> str:
    """获取客户端IP地址"""
    # 检查代理头
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip

    # 返回直接连接的IP
    if hasattr(request, "client") and request.client:
        return request.client.host

    return "unknown"


async def validate_spi_request(
    request: CloudSpiRequest,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_tt_logid: str = Header(..., description="全链路traceId"),
):
    """
    验证SPI请求的依赖

    Args:
        request: SPI请求对象
        credentials: 认证凭据
        x_tt_logid: 全链路追踪ID

    Returns:
        验证后的请求对象

    Raises:
        HTTPException: 验证失败时抛出异常
    """
    logger.info(
        "Validating SPI request",
        trace_id=x_tt_logid,
        app_id=request.appId,
        user_id=request.userId,
        method=request.method,
        event_type="spi_validation_start",
    )

    # 基础验证
    if not request.authId:
        logger.error(
            "Missing authId in SPI request",
            trace_id=x_tt_logid,
            app_id=request.appId,
            event_type="spi_validation_error",
        )
        raise HTTPException(status_code=400, detail="authId is required")

    if not request.appId or request.appId <= 0:
        logger.error(
            "Invalid appId in SPI request",
            trace_id=x_tt_logid,
            app_id=request.appId,
            event_type="spi_validation_error",
        )
        raise HTTPException(status_code=400, detail="Valid appId is required")

    if not request.method:
        logger.error(
            "Missing method in SPI request",
            trace_id=x_tt_logid,
            app_id=request.appId,
            event_type="spi_validation_error",
        )
        raise HTTPException(status_code=400, detail="method is required")

    # 验证用户ID
    if request.userId <= 0 or request.subUserId < 0:
        logger.error(
            "Invalid user IDs in SPI request",
            trace_id=x_tt_logid,
            app_id=request.appId,
            user_id=request.userId,
            sub_user_id=request.subUserId,
            event_type="spi_validation_error",
        )
        raise HTTPException(status_code=400, detail="Valid user IDs are required")

    # 验证用户类型
    if request.userType not in [0, 1]:
        logger.error(
            "Invalid userType in SPI request",
            trace_id=x_tt_logid,
            app_id=request.appId,
            user_type=request.userType,
            event_type="spi_validation_error",
        )
        raise HTTPException(
            status_code=400, detail="userType must be 0 (main) or 1 (sub)"
        )

    # 验证数据字段
    if not request.data:
        logger.error(
            "Missing data field in SPI request",
            trace_id=x_tt_logid,
            app_id=request.appId,
            event_type="spi_validation_error",
        )
        raise HTTPException(status_code=400, detail="data field is required")

    # 验证JSON格式
    try:
        import json

        json.loads(request.data)
    except json.JSONDecodeError as e:
        logger.error(
            "Invalid JSON in data field",
            trace_id=x_tt_logid,
            app_id=request.appId,
            error_message=str(e),
            data_preview=request.data[:100] if request.data else "empty",
            event_type="spi_validation_error",
        )
        raise HTTPException(
            status_code=400, detail="data field must contain valid JSON"
        )

    logger.info(
        "SPI request validation passed",
        trace_id=x_tt_logid,
        app_id=request.appId,
        method=request.method,
        event_type="spi_validation_complete",
    )

    return request


async def get_user_context(
    request: Request,
    x_user_id: Optional[str] = Header(None),
    x_app_id: Optional[str] = Header(None),
    x_tenant_id: Optional[str] = Header(None),
) -> Dict[str, Any]:
    """
    获取用户上下文信息

    Args:
        request: HTTP请求对象
        x_user_id: 用户ID头
        x_app_id: 应用ID头
        x_tenant_id: 租户ID头

    Returns:
        用户上下文字典
    """
    context = {}

    # 从请求头获取
    if x_user_id:
        try:
            context["user_id"] = int(x_user_id)
        except ValueError:
            logger.warning("Invalid user_id in header", user_id=x_user_id)

    if x_app_id:
        try:
            context["app_id"] = int(x_app_id)
        except ValueError:
            logger.warning("Invalid app_id in header", app_id=x_app_id)

    if x_tenant_id:
        context["tenant_id"] = x_tenant_id

    # 从请求状态获取（如果之前设置过）
    if hasattr(request.state, "user_id"):
        context["user_id"] = request.state.user_id

    if hasattr(request.state, "app_id"):
        context["app_id"] = request.state.app_id

    if hasattr(request.state, "tenant_id"):
        context["tenant_id"] = request.state.tenant_id

    # 添加请求信息
    context.update(
        {
            "request_method": request.method,
            "request_path": request.url.path,
            "client_ip": _get_client_ip(request),
        }
    )

    logger.debug("User context extracted", context=context)

    return context


async def require_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> HTTPAuthorizationCredentials:
    """
    要求认证的依赖

    Args:
        credentials: 认证凭据

    Returns:
        认证凭据

    Raises:
        HTTPException: 未认证时抛出异常
    """
    if not credentials:
        logger.warning("Missing authentication credentials")
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    logger.info("Authentication successful", scheme=credentials.scheme)
    return credentials


async def optional_auth(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[HTTPAuthorizationCredentials]:
    """
    可选认证的依赖

    Args:
        credentials: 认证凭据

    Returns:
        认证凭据或None
    """
    if credentials:
        logger.info("Optional authentication provided", scheme=credentials.scheme)
    else:
        logger.debug("No authentication provided (optional)")

    return credentials


def create_context_dependency(**default_context):
    """
    创建带有默认上下文的依赖

    Args:
        **default_context: 默认上下文参数

    Returns:
        依赖函数
    """

    async def context_dependency(request: Request, **kwargs) -> Dict[str, Any]:
        context = default_context.copy()
        context.update(kwargs)

        # 添加请求信息
        context.update(
            {
                "request_method": request.method,
                "request_path": request.url.path,
                "client_ip": _get_client_ip(request),
            }
        )

        return context

    return context_dependency


# 预定义的上下文依赖
user_context_dependency = Depends(get_user_context)
auth_dependency = Depends(require_auth)
optional_auth_dependency = Depends(optional_auth)
spi_validation_dependency = Depends(validate_spi_request)
request_logger_dependency = Depends(get_request_logger)
