"""
日志格式化器模块
"""
import logging
import json
from datetime import datetime
from typing import Any, Dict
import traceback


class BaseFormatter(logging.Formatter):
    """基础格式化器"""

    def __init__(
        self, service_name: str = "micro-backend", service_version: str = "0.1.0"
    ):
        super().__init__()
        self.service_name = service_name
        self.service_version = service_version

    def _format_exception(self, exc_info: Any) -> str:
        """格式化异常信息"""
        if exc_info:
            return "".join(traceback.format_exception(*exc_info))
        return ""

    def _get_extra_fields(self, record: logging.LogRecord) -> Dict[str, Any]:
        """获取额外字段"""
        extra_fields = {}

        # 添加标准字段
        extra_fields.update(
            {
                "timestamp": datetime.fromtimestamp(record.created).isoformat() + "Z",
                "level": record.levelname,
                "logger": record.name,
                "service_name": self.service_name,
                "service_version": self.service_version,
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno,
            }
        )

        # 添加自定义字段
        for key, value in record.__dict__.items():
            if key not in {
                "name",
                "msg",
                "args",
                "levelname",
                "levelno",
                "pathname",
                "filename",
                "module",
                "lineno",
                "funcName",
                "created",
                "msecs",
                "relativeCreated",
                "thread",
                "threadName",
                "processName",
                "process",
                "getMessage",
                "exc_info",
                "exc_text",
                "stack_info",
                "message",
            }:
                extra_fields[key] = value

        return extra_fields


class ConsoleFormatter(BaseFormatter):
    """控制台格式化器"""

    def __init__(
        self, service_name: str = "micro-backend", service_version: str = "0.1.0"
    ):
        super().__init__(service_name, service_version)

    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录"""
        extra_fields = self._get_extra_fields(record)

        # 构建消息
        message = record.getMessage()

        # 简化格式化主要信息
        formatted = (
            f"[{record.levelname}] "
            f"{extra_fields['timestamp']} "
            f"{record.name} "
            f"- {message}"
        )

        # 添加上下文信息
        context_parts = []

        # 请求ID
        if hasattr(record, "request_id"):
            context_parts.append(f"req_id={record.request_id}")

        # 用户ID
        if hasattr(record, "user_id"):
            context_parts.append(f"user_id={record.user_id}")

        # 应用ID
        if hasattr(record, "app_id"):
            context_parts.append(f"app_id={record.app_id}")

        # 方法名
        if hasattr(record, "method"):
            context_parts.append(f"method={record.method}")

        # 耗时
        if hasattr(record, "duration_ms"):
            context_parts.append(f"duration={record.duration_ms}ms")

        if context_parts:
            formatted += f" | {' '.join(context_parts)}"

        # 添加异常信息
        if record.exc_info:
            formatted += f"\n{self._format_exception(record.exc_info)}"

        return formatted


class JsonFormatter(BaseFormatter):
    """JSON格式化器"""

    def format(self, record: logging.LogRecord) -> str:
        """格式化日志记录为JSON"""
        extra_fields = self._get_extra_fields(record)

        # 添加消息
        extra_fields["message"] = record.getMessage()

        # 添加异常信息
        if record.exc_info:
            extra_fields["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": self._format_exception(record.exc_info),
            }

        return json.dumps(extra_fields, ensure_ascii=False, default=str)
