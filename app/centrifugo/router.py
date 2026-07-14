import logging
from datetime import datetime

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request

from app.auth.current_user import user_data
from app.auth.oauth2 import JwtHandler
from app.auth.schemas import ValidateUserSchema

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Centrifugo Services Api"])


@router.post("/centrifugo/refresh")
async def cent_acces_refresh(request: Request):
    """
    Технический поинт для восстановления access токена для websocket коннекта

    РУКАМИ НЕ ТРОГАТЬ (убьет)
    """

    new_date = int(round(datetime.now().timestamp())) + 60

    return {"result": {"expire_at": new_date}}


@router.post("/centrifugo/sub-refresh")
async def cent_sub_acces_refresh(request: Request):
    """
    Технический поинт для восстановления access токена для подключения к чатам

    РУКАМИ НЕ ТРОГАТЬ (убьет)
    """

    new_date = int(round(datetime.now().timestamp())) + 5

    return {"result": {"expire_at": new_date}}


@router.post("/centrifugo/connect")
async def cent_on_connect(request: Request):
    """
    Технический поинт для восстановления access токена для подключения к чатам

    РУКАМИ НЕ ТРОГАТЬ (убьет)
    """

    logger.debug("Centrifugo connect request received: %s", request)


@router.get("/centrifugo/ws/sub-token")
async def get_cent_sub_token(channel_id: str, user: ValidateUserSchema = Depends(user_data)):
    """Токен для подключения юзера к чату"""
    jwt = JwtHandler()
    return await jwt.create_centrifugo_sub_token(user_id=user.user_id, channel=channel_id)


@router.get("/centrifugo/ws/access-token")
async def get_cent_acces_token(user: ValidateUserSchema = Depends(user_data)):
    """Токен для подключения юзера к сокету"""
    jwt = JwtHandler()
    return await jwt.create_centrifugo_access_token(user.user_id)


