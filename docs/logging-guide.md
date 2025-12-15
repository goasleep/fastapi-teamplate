# 日志系统使用指南

本文档介绍 micro-backend 项目中日志系统的使用方法和最佳实践。

## 📚 目录

- [快速开始](#快速开始)
- [基础用法](#基础用法)
- [高级功能](#高级功能)
- [中间件说明](#中间件说明)
- [配置说明](#配置说明)
- [最佳实践](#最佳实践)
- [故障排除](#故障排除)

## 🚀 快速开始

### 1. 获取日志记录器

```python
from src.logger import get_logger

# 获取当前模块的日志记录器
logger = get_logger(__name__)

# 或者指定特定名称
logger = get_logger("my_module")
```

### 2. 基础日志记录

```python
logger.info("用户登录成功", user_id=123, username="john_doe")
logger.warning("密码即将过期", user_id=123, days_left=7)
logger.error("数据库连接失败", error_code=500, exc_info=True)
```

## 📝 基础用法

### 日志级别

```python
logger.debug("调试信息", detail="详细调试数据")
logger.info("一般信息", operation="user_login")
logger.warning("警告信息", issue="deprecated_api")
logger.error("错误信息", error_type="database_error")
logger.critical("严重错误", system_failure=True)
```

### 结构化日志字段

```python
logger.info(
    "操作完成",
    # 业务字段
    user_id=123,
    app_id=456,
    operation="save_data",
    
    # 技术字段
    duration_ms=150,
    status_code=200,
    event_type="operation_complete"
)
```

## 🔧 高级功能

### 1. 上下文管理

自动上下文注入（推荐）：
```python
# 中间件会自动注入请求上下文，无需手动操作
# 自动包含：request_id, user_id, app_id, trace_id, method, path等
```

手动上下文管理：
```python
from src.logger import log_context

# 临时添加上下文信息
with log_context(session_id="abc123", tenant="company_a"):
    logger.info("业务操作")  # 自动包含session_id和tenant
    # 在这个块内，所有日志都会包含上下文信息
```

### 2. 性能监控

```python
from src.logger import log_performance

# 监控操作耗时
with log_performance("database_query"):
    result = db.query("SELECT * FROM users")
    # 自动记录开始、完成和耗时信息
```

### 3. 依赖注入（FastAPI）

```python
from src.dependencies import request_logger_dependency
from fastapi import Depends

@app.get("/api/users")
async def get_users(
    logger = Depends(request_logger_dependency)  # 自动注入带上下文的日志记录器
):
    logger.info("获取用户列表")
    return await user_service.get_users()
```

## ⚙️ 配置说明

### 环境变量配置

```bash
# 基础配置
export LOG_LEVEL=INFO                    # DEBUG, INFO, WARNING, ERROR, CRITICAL
export LOG_FORMAT=console                # console, json
export SERVICE_NAME=micro-backend
export SERVICE_VERSION=1.0.0

# 日志文件配置
export LOG_FILE_PATH=/var/log/app.log
export LOG_FILE_MAX_SIZE=10485760      # 10MB
export LOG_FILE_BACKUP_COUNT=5

# 功能开关
export LOG_INCLUDE_REQUEST_ID=true
export LOG_INCLUDE_USER_CONTEXT=true
export LOG_INCLUDE_PERFORMANCE_METRICS=true
```

### 代码配置

```python
from src.logger import setup_logging, LoggingConfig

# 自定义配置
config = LoggingConfig()
config.log_level = "DEBUG"
config.log_format = "json"
config.service_name = "my-service"

# 应用配置
setup_logging(config=config)
```

## 📋 日志输出示例

### 控制台格式

```bash
[INFO] 2025-12-15T19:00:37.357Z src.router - Health check requested | event_type=health_check
[INFO] 2025-12-15T19:00:37.357Z fastapi - HTTP request started | req_id=90ebe402-1d62-4a13-8253-afe2a71d7fdf method=GET path=/heartbeat
[INFO] 2025-12-15T19:00:37.357Z src.router - SPI request received | event_type=spi_request_start method=saveItem app_id=456
[INFO] 2025-12-15T19:00:37.357Z fastapi - HTTP request completed | event_type=http_request_complete method=GET process_time_ms=1.88 status_code=200
```

### JSON格式

```json
{
  "timestamp": "2025-12-15T19:00:37.357Z",
  "level": "INFO",
  "message": "SPI request received",
  "logger": "src.router",
  "request_id": "90ebe402-1d62-4a13-8253-afe2a71d7fdf",
  "method": "saveItem",
  "app_id": 456,
  "user_id": 789,
  "event_type": "spi_request_start",
  "service_name": "micro-backend",
  "service_version": "0.1.0"
}
```

## 🎯 最佳实践

### 1. 日志级别使用

```python
# ✅ 推荐：根据场景选择合适级别
logger.debug("详细调试信息", data=complex_object)     # 开发调试
logger.info("重要业务事件", user_action="login")      # 业务流程
logger.warning("潜在问题", api_version="deprecated")    # 兼容性问题
logger.error("需要处理的错误", error_code=400)       # 业务错误
logger.critical("系统故障", database_down=True)     # 严重问题

# ❌ 避免：无差别使用debug级别
logger.debug("用户登录", user_id=123)  # 过于详细，生产环境应避免
```

## 🔄 中间件协同工作流程

### 请求处理流程

```mermaid
graph TD
    A[HTTP请求] --> B[BusinessLoggingMiddleware]
    B --> C[StructuredLoggingMiddleware]
    C --> D[业务逻辑处理]
    D --> E[其他中间件]
    E --> F[响应返回]
    F --> G[StructuredLoggingMiddleware]
    G --> H[BusinessLoggingMiddleware]
    H --> I[日志记录完成]
```

### 详细处理步骤

1. **请求到达**: BusinessLoggingMiddleware 首先处理，提取业务上下文
2. **上下文注入**: 将业务信息注入到请求上下文中
3. **HTTP日志**: StructuredLoggingMiddleware 记录HTTP请求详情
4. **业务执行**: 业务逻辑执行，自动包含上下文信息
5. **响应处理**: 所有中间件按相反顺序处理响应
6. **完成日志**: 最后再次记录业务事件

### 中间件数据流

```python
# 请求上下文会在中间件之间传递
context = {
    "app_id": 456,           # 从BusinessLoggingMiddleware提取
    "user_id": 789,           # 从BusinessLoggingMiddleware提取
    "request_id": "uuid-xxx",     # 从LoggingMiddleware生成
    "trace_id": "trace-123"      # 从x-tt-logid头提取
}

# 业务日志自动包含完整上下文
logger.info("SPI请求处理", **context)  # 自动包含所有上下文信息
```

### 2. 消息格式

```python
# ✅ 推荐：清晰、结构化的消息
logger.info(
    "用户操作完成",
    operation="user_login",
    user_id=123,
    ip_address="192.168.1.1",
    duration_ms=45
)

# ❌ 避免：模糊或无结构的消息
logger.info("用户做了点什么")  # 不清晰，缺乏上下文
logger.info(f"用户 {user_id} 登录")  # 难以编程方式处理
```

### 3. 上下文信息

```python
# ✅ 推荐：利用自动上下文
# 中间件自动注入：request_id, user_id, app_id, trace_id
logger.info("处理请求", method="POST", path="/api/users")

# 手动添加特定上下文
with log_context(tenant="company_a", feature="premium"):
    logger.info("执行业务逻辑")  # 包含tenant和feature信息
```

### 4. 错误处理

```python
# ✅ 推荐：结构化错误信息
try:
    result = await external_api_call()
except ExternalAPIError as e:
    logger.error(
        "外部API调用失败",
        api_endpoint="https://api.example.com",
        error_code=e.code,
        error_message=str(e),
        retry_count=3,
        exc_info=True  # 包含完整的堆栈信息
    )
    raise

# ❌ 避免：丢失上下文的错误
except Exception as e:
    logger.error(f"出错了: {e}")  # 缺乏结构化信息
```

### 5. 性能监控

```python
# ✅ 推荐：监控关键操作
with log_performance("database_query"):
    result = await db.fetch_large_dataset()
    
with log_performance("external_api_call"):
    response = await http_client.post(url, data)

# ❌ 避免：过度监控
with log_performance("simple_operation"):  # 简单操作不需要性能监控
    result = x + y
```

## 🔍 故障排除

### 常见问题

#### 1. 日志没有输出

```python
# 检查配置
import os
print(f"LOG_LEVEL: {os.getenv('LOG_LEVEL', 'not set')}")
print(f"LOG_FORMAT: {os.getenv('LOG_FORMAT', 'not set')}")

# 确保日志系统已初始化
from src.logger import setup_logging
setup_logging()
```

#### 2. 上下文信息缺失

```python
# 检查中间件顺序
# 确保 BusinessLoggingMiddleware 在 StructuredLoggingMiddleware 之前
app.add_middleware(BusinessLoggingMiddleware)
app.add_middleware(StructuredLoggingMiddleware)
```

#### 3. JSON格式问题

```python
# 检查环境变量
export LOG_FORMAT=json

# 或代码中设置
from src.logger import setup_logging, LoggingConfig
config = LoggingConfig()
config.log_format = "json"
setup_logging(config)
```

### 调试技巧

```python
# 临时启用调试级别
import os
os.environ['LOG_LEVEL'] = 'DEBUG'

# 检查当前配置
from src.logger import get_request_context
print("当前上下文:", get_request_context())

# 查看日志配置
from src.logger import logging_config
print("日志配置:", logging_config.get_logging_config())
```

## 📚 相关文档

- [API文档](http://localhost:8000/docs) - 查看所有接口
- [配置文件](../src/config.py) - 应用配置
- [日志模块源码](../src/logger/) - 详细实现

## 🆘 获取帮助

如果在使用过程中遇到问题，请：

1. 检查本文档的故障排除部分
2. 查看日志输出中的错误信息
3. 确认环境变量配置正确
4. 查看项目中的示例代码

---

*最后更新：2025-12-15*