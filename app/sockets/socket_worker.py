import logging

from app.chats.schemas import MessageOutSchema
from app.sockets.server import sio_server

logger = logging.getLogger(__name__)


class SocketWorker:

    async def send_chat_message(self, message_data: MessageOutSchema) -> None:
        logger.debug("Sending chat message to room %s", message_data.chat_id)
        data = message_data.dict()
        data.update({"created_at": str(message_data.created_at)})
        data.update({"user_id": str(message_data.user_id)})
        await sio_server.emit('chats', data=data, namespace='/socket', room=str(message_data.chat_id))

    async def send_notification(self, data) -> None:
        logger.debug("Sending notification to base room")
        await sio_server.emit('notify', data=data.dict(), namespace='/socket', room="base")

    async def send_private(self, user_id: str, data) -> None:
        logger.debug("Sending private notification to user %s", user_id)
        await sio_server.emit('private_notify', data=data.dict(), namespace='/socket', room=f"private:{user_id}")


socket_worket = SocketWorker()
