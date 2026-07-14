import enum
from typing import List

from sqlalchemy import Column, String, ForeignKey, TIMESTAMP, Integer, text, Boolean
from sqlalchemy.orm import relationship

from app.database.postgres import Base


class MessageType(str, enum.Enum):
    TEXT = "text"
    FILE = "file"
    MULTIDATA = "multidata"


class MessageFile(Base):
    __tablename__ = "message_files"
    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)

    message_id = Column(Integer, ForeignKey("messages.id"))

    file_name = Column(String)
    path = Column(String)
    is_photo = Column(Boolean)


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    chat_id = Column(Integer, ForeignKey("chats.id"))
    user_id = Column(String)

    body = Column(String)
    is_service = Column(Boolean, default=False)
    type: MessageType = Column(String)
    reply_to: int = Column(Integer)

    is_view = Column(Boolean, default=False)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    content: List[MessageFile] = relationship(
        "MessageFile",
        cascade="all, delete-orphan", lazy='joined'
    )