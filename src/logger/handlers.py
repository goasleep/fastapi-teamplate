"""
自定义日志处理器模块
"""
import logging
import logging.handlers
from typing import Dict, Any
from contextvars import ContextVar

# 上下文变量用于存储请求相关信息
request_context: ContextVar[Dict[str, Any]] = ContextVar("request_context", default={})


class ContextFilter(logging.Filter):
    """上下文过滤器 - 自动添加请求上下文信息到日志记录"""

    def filter(self, record: logging.LogRecord) -> bool:
        """添加上下文信息到日志记录"""
        context = request_context.get()

        # 添加请求相关字段
        for key, value in context.items():
            if hasattr(record, key):
                continue  # 避免覆盖已存在的字段
            setattr(record, key, value)

        return True


class SensitiveDataFilter(logging.Filter):
    """敏感数据过滤器 - 自动检测和脱敏敏感信息"""

    # 敏感字段模式
    SENSITIVE_PATTERNS = [
        "password",
        "passwd",
        "pwd",
        "secret",
        "token",
        "key",
        "auth",
        "credit_card",
        "ssn",
        "social_security",
        "phone",
        "email",
        "authorization",
        "bearer",
        "session",
        "cookie",
    ]

    def __init__(self, mask_char: str = "*", mask_length: int = 6):
        super().__init__()
        self.mask_char = mask_char
        self.mask_length = mask_length

    def filter(self, record: logging.LogRecord) -> bool:
        """过滤敏感数据"""
        # 检查消息中的敏感信息
        if hasattr(record, "msg") and isinstance(record.msg, str):
            record.msg = self._mask_sensitive_data(record.msg)

        # 检查额外字段中的敏感信息
        for attr_name in dir(record):
            if attr_name.startswith("_"):
                continue

            attr_value = getattr(record, attr_name, None)
            if isinstance(attr_value, str):
                masked_value = self._mask_sensitive_data(attr_value)
                if masked_value != attr_value:
                    setattr(record, attr_name, masked_value)
            elif isinstance(attr_value, dict):
                setattr(record, attr_name, self._mask_dict(attr_value))

        return True

    def _mask_sensitive_data(self, text: str) -> str:
        """脱敏文本中的敏感数据"""
        import re

        # 简单的敏感字段检测和脱敏
        for pattern in self.SENSITIVE_PATTERNS:
            # 匹配 key=value 格式
            regex = rf'({pattern}[\'"\s]*[:=][\'"\s]*)([^\'"\s,}}]+)'
            text = re.sub(
                regex,
                lambda m: f"{m.group(1)}{self.mask_char * self.mask_length}",
                text,
                flags=re.IGNORECASE,
            )

        return text

    def _mask_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """递归脱敏字典中的敏感数据"""
        masked_data = {}
        for key, value in data.items():
            if any(pattern in key.lower() for pattern in self.SENSITIVE_PATTERNS):
                if isinstance(value, str):
                    masked_data[key] = self.mask_char * self.mask_length
                else:
                    masked_data[key] = f"[MASKED_{type(value).__name__}]"
            elif isinstance(value, dict):
                masked_data[key] = self._mask_dict(value)
            elif isinstance(value, list):
                masked_data[key] = [
                    self._mask_dict(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                masked_data[key] = value

        return masked_data


class PerformanceFilter(logging.Filter):
    """性能过滤器 - 自动添加性能指标"""

    def __init__(self):
        super().__init__()
        self.start_times = {}

    def filter(self, record: logging.LogRecord) -> bool:
        """添加性能指标"""
        # 如果有开始时间，计算耗时
        if hasattr(record, "start_time"):
            import time

            duration_ms = (time.time() - record.start_time) * 1000
            record.duration_ms = round(duration_ms, 2)

        return True


def setup_contextual_logging():
    """设置上下文日志记录"""
    # 添加上下文过滤器到根日志记录器
    root_logger = logging.getLogger()
    context_filter = ContextFilter()
    sensitive_filter = SensitiveDataFilter()
    performance_filter = PerformanceFilter()

    # 为所有处理器添加过滤器
    for handler in root_logger.handlers:
        handler.addFilter(context_filter)
        handler.addFilter(sensitive_filter)
        handler.addFilter(performance_filter)


def update_request_context(**kwargs):
    """更新请求上下文"""
    current_context = request_context.get().copy()
    current_context.update(kwargs)
    request_context.set(current_context)


def get_request_context() -> Dict[str, Any]:
    """获取当前请求上下文"""
    return request_context.get().copy()


def clear_request_context():
    """清除请求上下文"""
    request_context.set({})
