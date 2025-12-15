from datetime import datetime
from typing import Dict, Any
import json

from fastapi import APIRouter, Header, Request

from .schemas import CloudSpiRequest, CloudSpiResponse, HeartbeatResponse
from .logger import get_logger, log_context, log_performance, log_async_function_call

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/heartbeat", response_model=HeartbeatResponse, status_code=200, tags=["Health"]
)
async def heartbeat():
    """
    健康检查接口

    Returns:
        HeartbeatResponse: 服务状态信息
    """
    logger.info("Health check requested", event_type="health_check")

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
    request: CloudSpiRequest,
    x_tt_logid: str = Header(..., description="全链路traceId"),
    http_request: Request = None,
):
    """
    微应用网关SPI接口

    Args:
        request: 微应用网关请求参数
        x_tt_logid: 全链路追踪ID
        http_request: HTTP请求对象

    Returns:
        CloudSpiResponse: 标准响应格式
    """
    # 设置请求上下文
    with log_context(
        trace_id=x_tt_logid,
        app_id=request.appId,
        user_id=request.userId,
        method=request.method,
        auth_id=request.authId,
    ):
        logger.info(
            "SPI request received",
            method=request.method,
            app_id=request.appId,
            user_id=request.userId,
            auth_id=request.authId,
            trace_id=x_tt_logid,
            event_type="spi_request_start",
        )

        # 根据method字段进行业务逻辑分发
        try:
            with log_performance("spi_method_dispatch"):
                result = await _dispatch_method(
                    request.method, request.data, request.appId
                )

            logger.info(
                "SPI request completed successfully",
                method=request.method,
                result_length=len(result) if result else 0,
                trace_id=x_tt_logid,
                event_type="spi_request_complete",
            )

            return CloudSpiResponse(code=0, message="success", data=result)

        except Exception as e:
            logger.error(
                "SPI request failed",
                method=request.method,
                error_type=type(e).__name__,
                error_message=str(e),
                trace_id=x_tt_logid,
                event_type="spi_request_error",
                exc_info=True,
            )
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
    logger.info(
        "Dispatching method call",
        method=method,
        app_id=app_id,
        data_length=len(data),
        event_type="method_dispatch",
    )

    # 这里可以根据不同的method实现不同的业务逻辑
    method_handlers: Dict[str, Any] = {
        "saveItem": _handle_save_item,
        "addProduct": _handle_add_product,
        "list": _handle_list,
        # 可以继续添加其他方法
    }

    handler = method_handlers.get(method)
    if not handler:
        logger.error(
            "Unsupported method called",
            method=method,
            app_id=app_id,
            available_methods=list(method_handlers.keys()),
            event_type="method_not_supported",
        )
        raise ValueError(f"Unsupported method: {method}")

    return await handler(data, app_id)


async def _handle_save_item(data: str, app_id: int) -> str:
    """处理保存商品逻辑"""
    logger.info(
        "Processing save item request",
        app_id=app_id,
        data_length=len(data),
        event_type="save_item_start",
    )

    # 验证JSON格式
    try:
        parsed_data = json.loads(data)
        logger.debug(
            "JSON validation passed", parsed_data_keys=list(parsed_data.keys())
        )
    except json.JSONDecodeError as e:
        logger.error(
            "Invalid JSON data in save item request",
            app_id=app_id,
            error_message=str(e),
            data_preview=data[:100] if data else "empty",
            event_type="json_validation_error",
        )
        raise ValueError("Invalid JSON data in 'data' field")

    # 实际业务逻辑实现
    result = f"Item saved successfully for app {app_id}"
    logger.info(
        "Item saved successfully",
        app_id=app_id,
        result=result,
        event_type="save_item_complete",
    )

    return result


@log_async_function_call()
async def _handle_add_product(data: str, app_id: int) -> str:
    """处理添加商品逻辑"""
    logger.info(
        "Processing add product request",
        app_id=app_id,
        data_length=len(data),
        event_type="add_product_start",
    )

    # 验证JSON格式
    try:
        parsed_data = json.loads(data)
        logger.debug(
            "JSON validation passed", parsed_data_keys=list(parsed_data.keys())
        )
    except json.JSONDecodeError as e:
        logger.error(
            "Invalid JSON data in add product request",
            app_id=app_id,
            error_message=str(e),
            data_preview=data[:100] if data else "empty",
            event_type="json_validation_error",
        )
        raise ValueError("Invalid JSON data in 'data' field")

    # 实际业务逻辑实现
    result = f"Product added successfully for app {app_id}"
    logger.info(
        "Product added successfully",
        app_id=app_id,
        result=result,
        event_type="add_product_complete",
    )

    return result


async def _handle_list(data: str, app_id: int) -> str:
    """处理列表查询逻辑"""
    logger.info(
        "Processing list request",
        app_id=app_id,
        data_length=len(data),
        event_type="list_start",
    )

    # 验证JSON格式
    try:
        parsed_data = json.loads(data)
        logger.debug(
            "JSON validation passed", parsed_data_keys=list(parsed_data.keys())
        )
    except json.JSONDecodeError as e:
        logger.error(
            "Invalid JSON data in list request",
            app_id=app_id,
            error_message=str(e),
            data_preview=data[:100] if data else "empty",
            event_type="json_validation_error",
        )
        raise ValueError("Invalid JSON data in 'data' field")

    # 实际业务逻辑实现
    result = f"List retrieved successfully for app {app_id}"
    logger.info(
        "List retrieved successfully",
        app_id=app_id,
        result=result,
        event_type="list_complete",
    )

    return result
