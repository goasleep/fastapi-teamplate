"""基础API测试"""

import pytest
from fastapi.testclient import TestClient
from src.main import app


@pytest.fixture
def client():
    """创建测试客户端"""
    with TestClient(app) as client:
        yield client


def test_endpoint(client: TestClient):
    """测试基础端点"""
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()

    assert data["message"] == "Micro Backend API is running"
    print("✅ 基础端点测试通过")


def test_heartbeat(client: TestClient):
    """测试心跳接口"""
    response = client.get("/heartbeat")

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "healthy"
    print("✅ 心跳接口测试通过")


def test_cloud_spi(client: TestClient):
    """测试SPI接口"""
    request_data = {
        "authId": "4463798",
        "appId": 7309428017548232244,
        "method": "list",
        "userId": 3166206980016925,
        "subUserId": 7309121521686158885,
        "data": '{"productId":"11111","size":10}',
        "userType": 1,
    }

    headers = {"x-tt-logid": "test-trace-id-12345"}

    response = client.post("/base/cloud/spi", json=request_data, headers=headers)

    assert response.status_code == 200
    data = response.json()

    assert data["code"] == 0
    print("✅ SPI接口测试通过")
