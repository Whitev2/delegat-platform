import enum
from typing import List

from sqlalchemy import Column, String, ForeignKey, TIMESTAMP, Integer, text, Boolean, BOOLEAN
from sqlalchemy.orm import relationship

from app.chats.chat_messages.models import Message
from app.database.postgres import Base




class ChatMember(Base):
    __tablename__ = "chat_members"
    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)

    chat_id = Column(Integer, ForeignKey("chats.id"))
    user_id = Column(String)


class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)

    is_active = Column(BOOLEAN, default=True)

    order_id = Column(Integer, ForeignKey("orders.id"))
    offer_id = Column(Integer, unique=True)

    members: List[ChatMember] = relationship(
        "ChatMember",
        cascade="all, delete-orphan", lazy='joined'
    )
    messages: List[Message] = relationship(
        "Message",
        cascade="all, delete-orphan", lazy='joined'
    )

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
