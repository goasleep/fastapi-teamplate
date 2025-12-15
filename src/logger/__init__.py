"""
日志模块入口
"""
import logging
import logging.config
from typing import Optional
import structlog
from contextlib import contextmanager

from .config import logging_config, LoggingConfig
from .handlers import (
    setup_contextual_logging,
    update_request_context,
    get_request_context,
    clear_request_context,
    ContextFilter,
    SensitiveDataFilter,
    PerformanceFilter,
)
from .middleware import LoggingMiddleware, BusinessLoggingMiddleware


# 全局变量
_is_configured = False


def setup_logging(
    config: Optional[LoggingConfig] = None,
    environment: Optional[str] = None,
    log_level: Optional[str] = None,
    log_format: Optional[str] = None,
    service_name: Optional[str] = None,
    service_version: Optional[str] = None,
) -> None:
    """
    设置日志系统

    Args:
        config: 日志配置对象，如果为None则使用默认配置
        environment: 环境名称
        log_level: 日志级别
        log_format: 日志格式
        service_name: 服务名称
        service_version: 服务版本
    """
    global _is_configured

    if _is_configured:
        return

    # 使用提供的配置或默认配置
    if config is None:
        config = logging_config

    # 覆盖配置参数
    if environment:
        config.environment = environment
    if log_level:
        config.log_level = log_level
    if log_format:
        config.log_format = log_format
    if service_name:
        config.service_name = service_name
    if service_version:
        config.service_version = service_version

    # 获取日志配置
    logging_dict = config.get_logging_config()

    # 添加文件处理器（如果配置了）
    config.add_file_handler(logging_dict)

    # 配置标准日志
    logging.config.dictConfig(logging_dict)

    # 设置上下文日志
    setup_contextual_logging()

    # 配置structlog
    _configure_structlog(config)

    _is_configured = True


def _configure_structlog(config: LoggingConfig) -> None:
    """配置structlog"""
    # 根据环境选择处理器
    if config.log_format.value == "json":
        processors = [
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer(),
        ]
    else:
        processors = [
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(colors=False),
        ]

    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: Optional[str] = None) -> structlog.stdlib.BoundLogger:
    """
    获取结构化日志记录器

    Args:
        name: 日志记录器名称，如果为None则使用调用模块的名称

    Returns:
        结构化日志记录器
    """
    if not _is_configured:
        setup_logging()

    if name is None:
        # 自动获取调用模块的名称
        import inspect

        frame = inspect.currentframe().f_back
        name = frame.f_globals.get("__name__", "unknown")

    return structlog.get_logger(name)


def get_standard_logger(name: Optional[str] = None) -> logging.Logger:
    """
    获取标准日志记录器

    Args:
        name: 日志记录器名称

    Returns:
        标准日志记录器
    """
    if not _is_configured:
        setup_logging()

    return logging.getLogger(name)


@contextmanager
def log_context(**kwargs):
    """
    日志上下文管理器

    Usage:
        with log_context(user_id=123, app_id=456):
            logger.info("This log will include user_id and app_id")
    """
    # 保存当前上下文
    old_context = get_request_context()

    try:
        # 更新上下文
        update_request_context(**kwargs)
        yield
    finally:
        # 恢复上下文
        clear_request_context()
        update_request_context(**old_context)


@contextmanager
def log_performance(
    operation_name: str, logger: Optional[structlog.stdlib.BoundLogger] = None
):
    """
    性能日志上下文管理器

    Usage:
        with log_performance("database_query"):
            result = db.query(...)
    """
    import time

    if logger is None:
        logger = get_logger(__name__)

    start_time = time.time()

    logger.info(
        f"Operation started: {operation_name}",
        operation_name=operation_name,
        event_type="operation_start",
    )

    try:
        yield
        duration = time.time() - start_time

        logger.info(
            f"Operation completed: {operation_name}",
            operation_name=operation_name,
            duration_ms=round(duration * 1000, 2),
            event_type="operation_complete",
        )

    except Exception as e:
        duration = time.time() - start_time

        logger.error(
            f"Operation failed: {operation_name}",
            operation_name=operation_name,
            duration_ms=round(duration * 1000, 2),
            error_type=type(e).__name__,
            error_message=str(e),
            event_type="operation_error",
            exc_info=True,
        )
        raise


def log_function_call(logger: Optional[structlog.stdlib.BoundLogger] = None):
    """
    函数调用日志装饰器

    Usage:
        @log_function_call()
        def my_function(arg1, arg2):
            return arg1 + arg2
    """
    import functools
    import inspect

    if logger is None:
        logger = get_logger(__name__)

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # 获取函数参数信息
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()

            # 记录函数调用开始
            logger.info(
                f"Function called: {func.__name__}",
                function_name=func.__name__,
                arguments=dict(bound_args.arguments),
                event_type="function_call_start",
            )

            try:
                result = func(*args, **kwargs)

                # 记录函数调用完成
                logger.info(
                    f"Function completed: {func.__name__}",
                    function_name=func.__name__,
                    result_type=type(result).__name__,
                    event_type="function_call_complete",
                )

                return result
            except Exception as e:
                # 记录函数调用错误
                logger.error(
                    f"Function failed: {func.__name__}",
                    function_name=func.__name__,
                    error_type=type(e).__name__,
                    error_message=str(e),
                    event_type="function_call_error",
                    exc_info=True,
                )
                raise

        return wrapper

    return decorator


def log_async_function_call(logger: Optional[structlog.stdlib.BoundLogger] = None):
    """
    异步函数调用日志装饰器

    Usage:
        @log_async_function_call()
        async def my_async_function(arg1, arg2):
            return arg1 + arg2
    """
    import functools
    import inspect

    if logger is None:
        logger = get_logger(__name__)

    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # 获取函数参数信息
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()

            # 记录函数调用开始
            logger.info(
                f"Async function called: {func.__name__}",
                function_name=func.__name__,
                arguments=dict(bound_args.arguments),
                event_type="async_function_call_start",
            )

            try:
                result = await func(*args, **kwargs)

                # 记录函数调用完成
                logger.info(
                    f"Async function completed: {func.__name__}",
                    function_name=func.__name__,
                    result_type=type(result).__name__,
                    event_type="async_function_call_complete",
                )

                return result
            except Exception as e:
                # 记录函数调用错误
                logger.error(
                    f"Async function failed: {func.__name__}",
                    function_name=func.__name__,
                    error_type=type(e).__name__,
                    error_message=str(e),
                    event_type="async_function_call_error",
                    exc_info=True,
                )
                raise

        return wrapper

    return decorator


# 导出主要组件
__all__ = [
    # 配置相关
    "setup_logging",
    "logging_config",
    "LoggingConfig",
    # 日志记录器
    "get_logger",
    "get_standard_logger",
    # 中间件
    "LoggingMiddleware",
    "BusinessLoggingMiddleware",
    # 上下文管理
    "log_context",
    "log_performance",
    # 函数装饰器
    "log_function_call",
    "log_async_function_call",
    # 上下文操作
    "update_request_context",
    "get_request_context",
    "clear_request_context",
    # 过滤器
    "ContextFilter",
    "SensitiveDataFilter",
    "PerformanceFilter",
]
