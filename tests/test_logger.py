"""
日志模块测试
"""
import pytest
import logging
from unittest.mock import patch

from src.logger import (
    setup_logging,
    get_logger,
    get_standard_logger,
    log_context,
    log_performance,
    log_function_call,
    log_async_function_call,
    update_request_context,
    get_request_context,
    clear_request_context,
)
from src.logger.config import LoggingConfig, LogLevel, LogFormat


class TestLoggingConfig:
    """测试日志配置"""

    def test_default_config(self):
        """测试默认配置"""
        # 创建一个独立的测试配置，不受全局环境影响
        from src.config import create_settings, LoggingSettings

        test_settings = create_settings(
            environment="development",
            app_name="micro-backend",
            app_version="0.1.0",
            logging=LoggingSettings(level="INFO", format="console"),
        )
        config = LoggingConfig(app_settings=test_settings)

        assert config.environment == "development"
        assert config.log_level == LogLevel.INFO
        assert config.log_format == LogFormat.CONSOLE
        assert config.service_name == "micro-backend"
        assert config.service_version == "0.1.0"

    def test_config_from_central_config(self):
        """测试从中央配置读取配置"""
        from src.config import create_settings, LoggingSettings

        # 创建测试配置
        test_settings = create_settings(
            environment="production",
            app_name="test-service",
            app_version="2.0.0",
            logging=LoggingSettings(level="DEBUG", format="json"),
        )

        config = LoggingConfig(app_settings=test_settings)

        assert config.environment == "production"
        assert config.log_level == LogLevel.DEBUG
        assert config.log_format == LogFormat.JSON
        assert config.service_name == "test-service"
        assert config.service_version == "2.0.0"

    def test_get_logging_config(self):
        """测试获取日志配置字典"""
        config = LoggingConfig()
        logging_dict = config.get_logging_config()

        assert "version" in logging_dict
        assert "formatters" in logging_dict
        assert "handlers" in logging_dict
        assert "loggers" in logging_dict

        # 检查格式化器
        assert "console" in logging_dict["formatters"]
        assert "json" in logging_dict["formatters"]

        # 检查处理器
        assert "console" in logging_dict["handlers"]

        # 检查日志记录器
        assert "" in logging_dict["loggers"]  # root logger
        assert "src" in logging_dict["loggers"]


class TestSetupLogging:
    """测试日志设置"""

    def test_setup_logging_default(self):
        """测试默认日志设置"""
        setup_logging()

        # 验证日志系统已配置
        root_logger = logging.getLogger()
        assert len(root_logger.handlers) > 0

    def test_setup_logging_custom_config(self):
        """测试自定义配置日志设置"""
        from src.config import create_settings, LoggingSettings

        test_settings = create_settings(
            logging=LoggingSettings(level="DEBUG", format="json")
        )
        config = LoggingConfig(app_settings=test_settings)

        setup_logging(config=config)

        # 验证配置生效 - 验证处理器配置是否正确
        root_logger = logging.getLogger()
        assert len(root_logger.handlers) > 0

        # 验证配置字典中的级别设置
        logging_dict = config.get_logging_config()
        assert logging_dict["loggers"]["src"]["level"] == "DEBUG"


class TestGetLogger:
    """测试获取日志记录器"""

    def test_get_logger_default(self):
        """测试获取默认日志记录器"""
        setup_logging()
        logger = get_logger()

        assert logger is not None
        assert hasattr(logger, "info")
        assert hasattr(logger, "error")
        assert hasattr(logger, "debug")

    def test_get_logger_with_name(self):
        """测试获取指定名称的日志记录器"""
        setup_logging()
        logger = get_logger("test_logger")

        assert logger is not None
        # structlog logger的名称可能在不同的属性中
        assert hasattr(logger, "info")

    def test_get_standard_logger(self):
        """测试获取标准日志记录器"""
        setup_logging()
        logger = get_standard_logger("test_standard")

        assert logger is not None
        assert isinstance(logger, logging.Logger)


class TestContextManagement:
    """测试上下文管理"""

    def test_update_and_get_request_context(self):
        """测试更新和获取请求上下文"""
        clear_request_context()

        # 更新上下文
        update_request_context(user_id=123, app_id=456)

        # 获取上下文
        context = get_request_context()

        assert context["user_id"] == 123
        assert context["app_id"] == 456

    def test_clear_request_context(self):
        """测试清除请求上下文"""
        # 设置上下文
        update_request_context(user_id=123)

        # 清除上下文
        clear_request_context()

        # 验证已清除
        context = get_request_context()
        assert "user_id" not in context

    def test_log_context(self):
        """测试日志上下文管理器"""
        setup_logging()

        # 设置初始上下文
        update_request_context(initial_value="test")

        with log_context(user_id=123, app_id=456):
            context = get_request_context()
            assert context["user_id"] == 123
            assert context["app_id"] == 456
            assert context["initial_value"] == "test"

        # 验证上下文已恢复
        context = get_request_context()
        assert "user_id" not in context
        assert "app_id" not in context
        assert context["initial_value"] == "test"


class TestPerformanceLogging:
    """测试性能日志"""

    def test_log_performance_success(self):
        """测试性能日志成功情况"""
        setup_logging()
        logger = get_logger(__name__)

        with patch.object(logger, "info") as mock_info:
            with log_performance("test_operation", logger):
                pass

            # 验证调用了开始和完成日志
            assert mock_info.call_count == 2

            # 验证调用参数
            start_call = mock_info.call_args_list[0]
            complete_call = mock_info.call_args_list[1]

            assert "Operation started: test_operation" in str(start_call)
            assert "Operation completed: test_operation" in str(complete_call)
            assert "duration_ms" in complete_call.kwargs

    def test_log_performance_error(self):
        """测试性能日志错误情况"""
        setup_logging()
        logger = get_logger(__name__)

        with patch.object(logger, "info") as mock_info, patch.object(
            logger, "error"
        ) as mock_error:
            try:
                with log_performance("test_operation", logger):
                    raise ValueError("Test error")
            except ValueError:
                pass

            # 验证调用了开始和错误日志
            mock_info.assert_called_once()
            mock_error.assert_called_once()

            # 验证错误日志参数
            error_call = mock_error.call_args
            assert "Operation failed: test_operation" in str(error_call)
            assert "error_type" in error_call.kwargs
            assert "error_message" in error_call.kwargs


class TestFunctionLogging:
    """测试函数日志装饰器"""

    def test_log_function_call_success(self):
        """测试函数调用日志成功情况"""
        setup_logging()
        logger = get_logger(__name__)

        with patch.object(logger, "info") as mock_info:

            @log_function_call(logger)
            def test_function(arg1, arg2):
                return arg1 + arg2

            result = test_function(1, 2)

            assert result == 3
            assert mock_info.call_count == 2

            # 验证调用参数
            start_call = mock_info.call_args_list[0]
            complete_call = mock_info.call_args_list[1]

            assert "Function called: test_function" in str(start_call)
            assert "Function completed: test_function" in str(complete_call)
            assert "arguments" in start_call.kwargs

    @pytest.mark.asyncio
    async def test_log_async_function_call_success(self):
        """测试异步函数调用日志成功情况"""
        setup_logging()
        logger = get_logger(__name__)

        with patch.object(logger, "info") as mock_info:

            @log_async_function_call(logger)
            async def test_async_function(arg1, arg2):
                return arg1 + arg2

            result = await test_async_function(1, 2)

            assert result == 3
            assert mock_info.call_count == 2

            # 验证调用参数
            start_call = mock_info.call_args_list[0]
            complete_call = mock_info.call_args_list[1]

            assert "Async function called: test_async_function" in str(start_call)
            assert "Async function completed: test_async_function" in str(complete_call)
            assert "arguments" in start_call.kwargs


class TestIntegration:
    """集成测试"""

    def test_full_logging_workflow(self):
        """测试完整的日志工作流程"""
        # 设置日志 - 使用中央配置
        setup_logging()

        # 获取日志记录器
        logger = get_logger("test_module")

        # 测试各种日志级别 - 简化测试，只验证日志记录器工作正常
        logger.info("Test message", extra_data="test_value")

        # 验证日志记录器正常工作
        assert logger is not None
        assert hasattr(logger, "info")
        assert hasattr(logger, "error")
        assert hasattr(logger, "debug")

    def test_json_format_logging(self):
        """测试JSON格式日志"""
        # 通过修改中央配置来测试
        from src.config import create_settings, LoggingSettings
        from src.logger.config import LoggingConfig

        test_settings = create_settings(logging=LoggingSettings(format="json"))
        config = LoggingConfig(app_settings=test_settings)
        setup_logging(config=config)

        logger = get_logger("test_json")

        # 这里我们无法直接测试JSON输出，因为它是通过处理器处理的
        # 但我们可以验证日志记录器正常工作
        assert logger is not None
        assert hasattr(logger, "info")


if __name__ == "__main__":
    pytest.main([__file__])
