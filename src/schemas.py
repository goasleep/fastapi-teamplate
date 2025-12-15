from typing import Optional
from pydantic import BaseModel, Field


class CloudSpiRequest(BaseModel):
    """微应用网关请求模型"""

    authId: str = Field(..., description="授权主体id, 如店铺id")
    authSubjectType: Optional[str] = Field("", description="授权类型，默认空是店铺")
    appId: int = Field(..., description="应用id")
    method: str = Field(..., description="调用方案，如saveItem、addProduct")
    userId: int = Field(..., description="店铺主账号")
    subUserId: int = Field(..., description="店铺子账号")
    userType: int = Field(..., description="0表示主账号 1表示子账号")
    data: str = Field(..., description="业务参数，可以是json string")


class CloudSpiResponse(BaseModel):
    """微应用网关响应模型"""

    code: int = Field(0, description="响应码，0表示成功")
    message: str = Field("success", description="响应消息")
    data: Optional[str] = Field(None, description="响应数据")


class HeartbeatResponse(BaseModel):
    """心跳响应模型"""

    status: str = Field("healthy", description="服务状态")
    timestamp: str = Field(..., description="时间戳")
    service: str = Field("micro-backend", description="服务名称")
