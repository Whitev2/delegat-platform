import json
from datetime import datetime
from typing import List, Union

from pydantic.main import BaseModel

from app.chats.chat_messages.models import MessageType


class BaseChatMessageSchema(BaseModel):
    message: str


class CreateUserRoomSchema(BaseModel):
    order_id: int
    offer_id: int
    customer_id: str
    provider_id: str


class ReadMessageSchema(BaseModel):
    chat_id: int
    message_id: int


class MessageSchema(BaseModel):
    chat_id: int
    message_id: int


class UnreadCountSchema(BaseModel):
    count: int


class SaveMessageSchema(BaseModel):
    chat_id: int
    reply_to: Union[int, None]
    body: Union[str, None]

    @classmethod
    def __get_validators__(cls):
        yield cls.validate_to_json

    @classmethod
    def validate_to_json(cls, value):
        if isinstance(value, str):
            return cls(**json.loads(value))
        return value


class MessageContentSchema(BaseModel):
    file_name: str
    path: str
    is_photo: bool


class MessageOutSchema(BaseModel):
    id: int
    user_id: str
    chat_id: int
    is_view: bool
    is_service: bool
    reply_to: Union[int, None]
    body: Union[str, None]
    type: MessageType
    contents: Union[List[MessageContentSchema], None] = []
    created_at: datetime


class ChatOutSchema(BaseModel):
    chat_id: int
    users: List[str]
