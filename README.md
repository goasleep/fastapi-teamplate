# Micro Backend API

基于FastAPI最佳实践构建的微应用网关后端服务，符合微应用网关接口规范。

## 项目结构

```
micro-backend/
├── src/                           # 应用源代码目录
│   ├── __init__.py               # 包初始化文件
│   ├── main.py                   # FastAPI应用初始化
│   ├── router.py                 # API路由定义
│   └── schemas.py                # Pydantic数据模型
├── tests/                         # 测试代码目录
│   ├── __init__.py               # 测试包初始化文件
│   ├── test_basic.py             # 基础API测试
│   └── test_api.py               # 详细API接口测试
├── main.py                       # 应用入口点
├── pyproject.toml               # 项目配置和依赖
├── uv.lock                      # 锁定依赖版本
└── README.md                     # 项目说明文档
```

## 快速开始

### 安装依赖
```bash
uv sync
```

### 启动服务
```bash
uv run python main.py
```

服务将在 http://127.0.0.1:8000 启动

## API接口

### 1. 健康检查接口

**GET** `/heartbeat`

检查服务健康状态

**响应示例:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-15T17:43:53.809674",
  "service": "micro-backend"
}
```

### 2. 微应用网关SPI接口

**POST** `/base/cloud/spi`

微应用网关统一接口，根据method字段进行业务逻辑分发

**请求头:**
- `x-tt-logid`: 全链路追踪ID

**请求体:**
```json
{
  "authId": "4463798",
  "authSubjectType": "",
  "appId": 7309428017548232244,
  "method": "list",
  "userId": 3166206980016925,
  "subUserId": 7309121521686158885,
  "data": "{\"productId\":\"11111\",\"size\":10}",
  "userType": 1
}
```

**响应示例:**
```json
{
  "code": 0,
  "message": "success",
  "data": "List retrieved successfully for app 7309428017548232244"
}
```

### 支持的method方法

- `list`: 列表查询
- `saveItem`: 保存商品
- `addProduct`: 添加商品

## API文档

启动服务后，可以访问以下地址查看交互式API文档：

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 测试

### 运行测试
```bash
# 运行所有测试
uv run pytest tests/ -v

# 运行特定测试文件
uv run pytest tests/test_basic.py -v

# 运行特定测试类
uv run pytest tests/test_api.py::TestHealthAPI -v

# 运行特定测试方法
uv run pytest tests/test_api.py::TestCloudSPI::test_cloud_spi_list_method_success -v
```

### 测试架构
- 使用 FastAPI 官方推荐的 `TestClient` 进行测试
- 所有测试函数都是同步的（`def` 而非 `async def`）
- 测试客户端调用也是同步的（无需 `await`）
- 使用 pytest fixtures 创建测试客户端
- 测试覆盖了所有API端点的成功和失败场景

### 测试文件说明
- `test_basic.py`: 基础API功能测试，包括根路径、心跳和SPI接口的基本功能
- `test_api.py`: 详细的API接口测试，包括各种边界条件和错误处理

## 开发说明

### 技术栈
- Python 3.10+
- FastAPI
- Pydantic (数据验证)
- uv (包管理器)
- uvicorn (ASGI服务器)
- pytest (测试框架)
- ruff (代码格式化和检查)
- pre-commit (Git钩子管理)

### 代码质量工具

#### Ruff
项目使用 Ruff 作为代码格式化和检查工具，它结合了代码格式化、导入排序和代码检查功能。

```bash
# 检查代码问题
uv run ruff check .

# 自动修复可修复的问题
uv run ruff check . --fix

# 格式化代码
uv run ruff format .

# 同时检查和格式化
uv run ruff check . --fix && uv run ruff format .
```

#### Pre-commit Hooks
项目配置了 pre-commit hooks，确保每次提交前自动执行代码质量检查：

```bash
# 安装 pre-commit hooks
uv run pre-commit install

# 手动运行所有 hooks
uv run pre-commit run --all-files

# 运行特定 hook
uv run pre-commit run ruff --all-files
```

### 最佳实践
- 使用异步路由处理I/O操作
- Pydantic模型进行数据验证和序列化
- 链路追踪ID记录到日志
- 标准化的错误处理和响应格式
- 模块化的项目结构
- 使用FastAPI的TestClient进行同步测试
- 提交代码前确保通过所有 pre-commit hooks 检查
- 遵循 Ruff 代码风格规范

### 添加新的业务方法

1. 在 `src/router.py` 的 `_dispatch_method` 函数中添加新的方法映射
2. 实现对应的处理函数
3. 为新方法编写相应的测试用例
4. 更新API文档

## 测试示例

```bash
# 健康检查
curl http://127.0.0.1:8000/heartbeat

# 微应用网关接口 - 列表查询
curl --location 'http://127.0.0.1:8000/base/cloud/spi' \
--header 'x-tt-logid: 20240117170324B16B04B3740E6C178DFC' \
--header 'Content-Type: application/json' \
--data '{
  "appId":7309428017548232244,
  "authId":"4463798",
  "authSubjectType":"",
  "method":"list",
  "userId":3166206980016925,
  "subUserId":7309121521686158885,
  "data":"{\"productId\":\"11111\",\"size\":10}",
  "userType":1
}'