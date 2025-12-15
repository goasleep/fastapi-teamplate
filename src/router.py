from datetime import datetime
from typing import Dict, Any
import json

from fastapi import APIRouter, Header

from .schemas import CloudSpiRequest, CloudSpiResponse, HeartbeatResponse


router = APIRouter()


@router.get(
    "/heartbeat", response_model=HeartbeatResponse, status_code=200, tags=["Health"]
)
async def heartbeat():
    """
    健康检查接口

    Returns:
        HeartbeatResponse: 服务状态信息
    """
    return HeartbeatResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        service="micro-backend",
    )


@router.post(
    "/base/cloud/spi",
    response_model=CloudSpiResponse,
    status_code=200,
    tags=["Cloud SPI"],
)
async def cloud_spi(
    request: CloudSpiRequest, x_tt_logid: str = Header(..., description="全链路traceId")
):
    """
    微应用网关SPI接口

    Args:
        request: 微应用网关请求参数
        x_tt_logid: 全链路追踪ID

    Returns:
        CloudSpiResponse: 标准响应格式
    """
    # 记录链路追踪ID到日志（实际应用中应该使用logger）
    print(
        f"[TRACE_ID] {x_tt_logid} - Received request: method={request.method}, appId={request.appId}"
    )

    # 根据method字段进行业务逻辑分发
    try:
        result = await _dispatch_method(request.method, request.data, request.appId)

        return CloudSpiResponse(code=0, message="success", data=result)
    except Exception as e:
        print(f"[TRACE_ID] {x_tt_logid} - Error: {str(e)}")
        return CloudSpiResponse(code=1, message=f"Error: {str(e)}", data=None)


async def _dispatch_method(method: str, data: str, app_id: int) -> str:
    """
    根据method分发业务逻辑

    Args:
        method: 调用方法名
        data: 业务参数JSON字符串
        app_id: 应用ID

    Returns:
        str: 处理结果
    """
    # 这里可以根据不同的method实现不同的业务逻辑
    method_handlers: Dict[str, Any] = {
        "saveItem": _handle_save_item,
        "addProduct": _handle_add_product,
        "list": _handle_list,
        # 可以继续添加其他方法
    }

    handler = method_handlers.get(method)
    if not handler:
        raise ValueError(f"Unsupported method: {method}")

    return await handler(data, app_id)


async def _handle_save_item(data: str, app_id: int) -> str:
    """处理保存商品逻辑"""
    # 验证JSON格式
    try:
        json.loads(data)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON data in 'data' field")

    # 实际业务逻辑实现
    return f"Item saved successfully for app {app_id}"


async def _handle_add_product(data: str, app_id: int) -> str:
    """处理添加商品逻辑"""
    # 验证JSON格式
    try:
        json.loads(data)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON data in 'data' field")

    # 实际业务逻辑实现
    return f"Product added successfully for app {app_id}"


async def _handle_list(data: str, app_id: int) -> str:
    """处理列表查询逻辑"""
    # 验证JSON格式
    try:
        json.loads(data)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON data in 'data' field")

    # 实际业务逻辑实现
    return f"List retrieved successfully for app {app_id}"
