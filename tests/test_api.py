"""API接口测试"""

import pytest
from async_asgi_testclient import TestClient


class TestHealthAPI:
    """健康检查接口测试"""

    @pytest.mark.asyncio
    async def test_heartbeat_success(self, client: TestClient):
        """测试心跳接口成功响应"""
        response = await client.get("/heartbeat")

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "healthy"
        assert data["service"] == "micro-backend"
        assert "timestamp" in data


class TestCloudSPI:
    """微应用网关SPI接口测试"""

    @pytest.mark.asyncio
    async def test_cloud_spi_list_method_success(self, client: TestClient):
        """测试SPI接口list方法成功响应"""
        request_data = {
            "authId": "4463798",
            "authSubjectType": "",
            "appId": 7309428017548232244,
            "method": "list",
            "userId": 3166206980016925,
            "subUserId": 7309121521686158885,
            "data": '{"productId":"11111","size":10}',
            "userType": 1,
        }

        headers = {"x-tt-logid": "test-trace-id-12345"}

        response = await client.post(
            "/base/cloud/spi", json=request_data, headers=headers
        )

        assert response.status_code == 200
        data = response.json()

        assert data["code"] == 0
        assert data["message"] == "success"
        assert "List retrieved successfully" in data["data"]

    @pytest.mark.asyncio
    async def test_cloud_spi_save_item_method_success(self, client: TestClient):
        """测试SPI接口saveItem方法成功响应"""
        request_data = {
            "authId": "4463798",
            "authSubjectType": "",
            "appId": 7309428017548232244,
            "method": "saveItem",
            "userId": 3166206980016925,
            "subUserId": 7309121521686158885,
            "data": '{"productId":"22222","name":"Test Product"}',
            "userType": 0,
        }

        headers = {"x-tt-logid": "test-trace-id-67890"}

        response = await client.post(
            "/base/cloud/spi", json=request_data, headers=headers
        )

        assert response.status_code == 200
        data = response.json()

        assert data["code"] == 0
        assert data["message"] == "success"
        assert "Item saved successfully" in data["data"]

    @pytest.mark.asyncio
    async def test_cloud_spi_add_product_method_success(self, client: TestClient):
        """测试SPI接口addProduct方法成功响应"""
        request_data = {
            "authId": "4463798",
            "authSubjectType": "",
            "appId": 7309428017548232244,
            "method": "addProduct",
            "userId": 3166206980016925,
            "subUserId": 7309121521686158885,
            "data": '{"productName":"New Product","price":99.99}',
            "userType": 0,
        }

        headers = {"x-tt-logid": "test-trace-id-11111"}

        response = await client.post(
            "/base/cloud/spi", json=request_data, headers=headers
        )

        assert response.status_code == 200
        data = response.json()

        assert data["code"] == 0
        assert data["message"] == "success"
        assert "Product added successfully" in data["data"]

    @pytest.mark.asyncio
    async def test_cloud_spi_unsupported_method_failure(self, client: TestClient):
        """测试SPI接口不支持的方法"""
        request_data = {
            "authId": "4463798",
            "authSubjectType": "",
            "appId": 7309428017548232244,
            "method": "unsupportedMethod",
            "userId": 3166206980016925,
            "subUserId": 7309121521686158885,
            "data": '{"test":"data"}',
            "userType": 0,
        }

        headers = {"x-tt-logid": "test-trace-id-error"}

        response = await client.post(
            "/base/cloud/spi", json=request_data, headers=headers
        )

        assert response.status_code == 200
        data = response.json()

        assert data["code"] == 1
        assert "Error" in data["message"]
        assert data["data"] is None

    @pytest.mark.asyncio
    async def test_cloud_spi_missing_required_field_failure(self, client: TestClient):
        """测试SPI接口缺少必需字段"""
        request_data = {
            "authId": "4463798",
            "authSubjectType": "",
            "appId": 7309428017548232244,
            # 缺少method字段
            "userId": 3166206980016925,
            "subUserId": 7309121521686158885,
            "data": '{"test":"data"}',
            "userType": 0,
        }

        headers = {"x-tt-logid": "test-trace-id-missing"}

        response = await client.post(
            "/base/cloud/spi", json=request_data, headers=headers
        )

        # 应该返回422验证错误
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_cloud_spi_invalid_json_data(self, client: TestClient):
        """测试SPI接口无效JSON数据"""
        request_data = {
            "authId": "4463798",
            "authSubjectType": "",
            "appId": 7309428017548232244,
            "method": "list",
            "userId": 3166206980016925,
            "subUserId": 7309121521686158885,
            "data": "invalid-json-string",
            "userType": 0,
        }

        headers = {"x-tt-logid": "test-trace-id-invalid"}

        response = await client.post(
            "/base/cloud/spi", json=request_data, headers=headers
        )

        assert response.status_code == 200
        data = response.json()

        # 应该处理JSON解析错误
        assert data["code"] == 1
        assert "Error" in data["message"]


class TestRootEndpoint:
    """根路径接口测试"""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, client: TestClient):
        """测试根路径接口"""
        response = await client.get("/")

        assert response.status_code == 200
        data = response.json()

        assert data["message"] == "Micro Backend API is running"
        assert data["docs"] == "/docs"
        assert data["version"] == "0.1.0"
