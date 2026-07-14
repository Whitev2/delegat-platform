from typing import List

from fastapi import APIRouter, HTTPException, status
from fastapi import Depends

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.chats.crud import ChatCrud
from app.chats.exceptions import ChatNotFound
from app.chats.schemas import ChatOutSchema, CreateUserRoomSchema, MessageOutSchema, BaseChatMessageSchema
from app.orders.exceptions import OrderNotFound

router = APIRouter(
    tags=["Chat API"]
)


@router.post("/chat/create", response_model=ChatOutSchema)
async def create_chat_room(data: CreateUserRoomSchema):
    return await ChatCrud.create_user_room(data)


@router.get("/order/{order_id}/offer/{offer_id}/chat/history", responses={200: {"model": List[MessageOutSchema],
                                                                                "description": "Success"},
                                                                          404: {"model": BaseChatMessageSchema,
                                                                                "description": "Not found"}
                                                                          })
async def chat_history(order_id: int, offer_id: int, page: int = 0, page_size: int = 15, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await ChatCrud.get_order_chat_history(order_id=order_id, offer_id=offer_id, page=page, page_size=page_size, user_id=user.user_id)
    except ChatNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)


@router.get("/order/{order_id}/offer/{offer_id}/chat/info", responses={200: {"model": ChatOutSchema,
                                                                             "description": "Success"},
                                                                       404: {"model": BaseChatMessageSchema,
                                                                             "description": "Not found"}
                                                                       })
async def chat_info(order_id: int, offer_id: int):
    try:
        return await ChatCrud.get_order_chat_info(order_id, offer_id)
    except ChatNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
