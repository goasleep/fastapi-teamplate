"""
FastAPI日志中间件模块
"""
import time
import uuid
from collections.abc import Callable
from typing import Any
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from .handlers import update_request_context, clear_request_context


class LoggingMiddleware(BaseHTTPMiddleware):
    """日志中间件 - 自动记录HTTP请求和响应信息"""

    def __init__(
        self,
        app: ASGIApp,
        *,
        logger_name: str = "fastapi",
        skip_paths: list = None,
        include_request_body: bool = False,
        include_response_body: bool = False,
        max_body_size: int = 1000,
    ):
        super().__init__(app)
        self.logger_name = logger_name
        self.skip_paths = skip_paths or ["/health", "/metrics", "/favicon.ico"]
        self.include_request_body = include_request_body
        self.include_response_body = include_response_body
        self.max_body_size = max_body_size

        from . import get_logger

        self.logger = get_logger(logger_name)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """处理HTTP请求"""
        # 生成请求ID
        request_id = str(uuid.uuid4())
        start_time = time.time()

        # 清除之前的上下文
        clear_request_context()

        # 设置请求上下文
        await self._setup_request_context(request, request_id)

        # 记录请求开始
        if not self._should_skip_path(request.url.path):
            await self._log_request_start(request, request_id, start_time)

        try:
            # 处理请求
            response = await call_next(request)

            # 计算处理时间
            process_time = time.time() - start_time

            # 记录响应
            if not self._should_skip_path(request.url.path):
                await self._log_response(request, response, request_id, process_time)

            # 添加响应头
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{process_time:.3f}s"

            return response

        except Exception as e:
            # 记录错误
            process_time = time.time() - start_time
            await self._log_error(request, e, request_id, process_time)
            raise

        finally:
            # 清除上下文
            clear_request_context()

    async def _setup_request_context(self, request: Request, request_id: str):
        """设置请求上下文"""
        context = {
            "request_id": request_id,
            "method": request.method,
            "url": str(request.url),
            "path": request.url.path,
            "query_params": dict(request.query_params),
            "client_ip": self._get_client_ip(request),
            "user_agent": request.headers.get("user-agent"),
        }

        # 添加用户信息（如果有）
        if hasattr(request.state, "user_id"):
            context["user_id"] = request.state.user_id

        if hasattr(request.state, "app_id"):
            context["app_id"] = request.state.app_id

        # 添加追踪ID（如果有）
        if "x-trace-id" in request.headers:
            context["trace_id"] = request.headers["x-trace-id"]

        # 添加请求体（如果启用且大小合适）
        if self.include_request_body:
            request_body = await self._get_request_body(request)
            if request_body:
                context["request_body"] = request_body

        update_request_context(**context)

    async def _log_request_start(
        self, request: Request, request_id: str, start_time: float
    ):
        """记录请求开始"""
        self.logger.info(
            "Request started",
            event_type="request_start",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            query_params=dict(request.query_params),
            client_ip=self._get_client_ip(request),
            user_agent=request.headers.get("user-agent"),
            start_time=start_time,
        )

    async def _log_response(
        self, request: Request, response: Response, request_id: str, process_time: float
    ):
        """记录响应"""
        # 根据状态码选择日志级别
        if response.status_code >= 500:
            self.logger.error(
                "Request completed with server error",
                event_type="request_complete",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                process_time_ms=round(process_time * 1000, 2),
            )
        elif response.status_code >= 400:
            self.logger.warning(
                "Request completed with client error",
                event_type="request_complete",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                process_time_ms=round(process_time * 1000, 2),
            )
        else:
            self.logger.info(
                "Request completed successfully",
                event_type="request_complete",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                process_time_ms=round(process_time * 1000, 2),
            )

    async def _log_error(
        self, request: Request, error: Exception, request_id: str, process_time: float
    ):
        """记录错误"""
        self.logger.error(
            "Request failed with exception",
            event_type="request_error",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            error_type=type(error).__name__,
            error_message=str(error),
            process_time_ms=round(process_time * 1000, 2),
            exc_info=True,
        )

    def _should_skip_path(self, path: str) -> bool:
        """判断是否跳过记录"""
        return any(skip_path in path for skip_path in self.skip_paths)

    def _get_client_ip(self, request: Request) -> str:
        """获取客户端IP"""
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


class BusinessLoggingMiddleware(BaseHTTPMiddleware):
    """业务日志中间件 - 专门用于业务逻辑日志"""

    def __init__(self, app: ASGIApp, logger_name: str = "business"):
        super().__init__(app)
        self.logger_name = logger_name
        from . import get_logger

        self.logger = get_logger(logger_name)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """处理业务日志"""
        # 提取业务相关信息
        business_context = await self._extract_business_context(request)

        # 更新上下文
        update_request_context(**business_context)

        try:
            response = await call_next(request)

            # 记录业务事件
            await self._log_business_event(request, response, business_context)

            return response

        except Exception as e:
            # 记录业务错误
            await self._log_business_error(request, e, business_context)
            raise

    async def _extract_business_context(self, request: Request) -> dict[str, Any]:
        """提取业务上下文"""
        context = {}

        # 从请求头提取业务信息
        if "x-app-id" in request.headers:
            context["app_id"] = request.headers["x-app-id"]

        if "x-user-id" in request.headers:
            context["user_id"] = request.headers["x-user-id"]

        if "x-tenant-id" in request.headers:
            context["tenant_id"] = request.headers["x-tenant-id"]

        # 从请求状态提取业务信息
        if hasattr(request.state, "user_id"):
            context["user_id"] = request.state.user_id

        if hasattr(request.state, "app_id"):
            context["app_id"] = request.state.app_id

        if hasattr(request.state, "tenant_id"):
            context["tenant_id"] = request.state.tenant_id

        # 从路径提取业务信息
        if "/api/v1/" in request.url.path:
            context["api_version"] = "v1"

        return context

    async def _log_business_event(
        self, request: Request, response: Response, context: dict[str, Any]
    ):
        """记录业务事件"""
        if request.url.path.startswith("/base/cloud/spi"):
            # SPI接口特殊处理
            log_data = {
                "event_type": "spi_request",
                "method": request.method,
                "app_id": context.get("app_id"),
                "user_id": context.get("user_id"),
                "status_code": response.status_code,
            }
            log_data.update(context)
            self.logger.info("SPI request processed", **log_data)

    async def _log_business_error(
        self, request: Request, error: Exception, context: dict[str, Any]
    ):
        """记录业务错误"""
        log_data = {
            "event_type": "business_error",
            "error_type": type(error).__name__,
            "error_message": str(error),
            "method": request.method,
            "path": request.url.path,
        }
        log_data.update(context)
        self.logger.error("Business logic error", exc_info=True, **log_data)
