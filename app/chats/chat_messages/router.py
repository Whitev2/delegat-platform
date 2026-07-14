from typing import List

from fastapi import APIRouter, Body, UploadFile, File
from fastapi import Depends, HTTPException, status

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.chats.crud import ChatCrud
from app.chats.schemas import MessageOutSchema, BaseChatMessageSchema, SaveMessageSchema, ReadMessageSchema, \
    UnreadCountSchema, MessageSchema
from app.sockets.socket_worker import socket_worket

router = APIRouter(
    tags=["Message API"]
)


@router.post("/chat/send/message", responses={200: {"description": "Successfully", "model": MessageOutSchema},
                                              400: {"model": BaseChatMessageSchema,
                                                    "description": "Message not delivered"},
                                              500: {"model": BaseChatMessageSchema,
                                                    "description": "Server error"}
                                              })
async def send_message(data: SaveMessageSchema = Body(...),
                       files: List[UploadFile] = File(None),
                       user: ValidateUserSchema = Depends(user_data)):
    """При 400 ошибке предложить повторить попытку"""

    msg = await ChatCrud.save_message(user_id=user.user_id, message_data=data, files=files)
    if msg is None:
        raise HTTPException(detail="Message not delivered", status_code=status.HTTP_400_BAD_REQUEST)
    await socket_worket.send_chat_message(msg)
    return msg


@router.post("/chat/message/read")
async def read_message(data: ReadMessageSchema, user: ValidateUserSchema = Depends(user_data)):
    await ChatCrud.read_message(data=data, user_id=user.user_id)
    return "OK"


@router.get("/chat/message/unread_read/count", response_model=UnreadCountSchema)
async def read_message(chat_id: int, user: ValidateUserSchema = Depends(user_data)):
    return await ChatCrud.get_unread_message_count(chat_id=chat_id, user_id=user.user_id)


@router.post("/chat/send/file")
async def send_file():
    pass


@router.get("/chat/{chat_id}/message/{message_id}", response_model=MessageOutSchema)
async def get_message(chat_id: int, message_id: int, user: ValidateUserSchema = Depends(user_data)):
    return await ChatCrud.get_message(chat_id=chat_id, message_id=message_id, user_id=user.user_id)
