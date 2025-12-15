"""pytest配置文件"""

import sys
import os
import pytest
from async_asgi_testclient import TestClient

# 添加src目录到Python路径，这样所有测试文件都可以直接导入src模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# 设置测试环境变量 - 使用模块化配置格式
os.environ["ENVIRONMENT"] = "testing"
os.environ["LOG__LEVEL"] = "DEBUG"

from src.main import app  # inited FastAPI app  # noqa: E402


@pytest.fixture
async def client() -> TestClient:
    """创建异步测试客户端"""
    async with TestClient(app) as client:
        yield client
