from typing import List

from fastapi import UploadFile
from sqlalchemy import exc, select, update

from app.centrifugo.crud import centrifugo
from app.chats.chat_messages.models import MessageType, Message, MessageFile
from app.chats.exceptions import ChatNotFound, UserNotInChat, MessageNotFound, AccessDenied
from app.chats.models import Chat, ChatMember
from app.chats.schemas import CreateUserRoomSchema, ChatOutSchema, SaveMessageSchema, MessageOutSchema, \
    MessageContentSchema, ReadMessageSchema, UnreadCountSchema
from app.database.object_storage import s3
from app.database.postgres import Postgres
from app.orders.exceptions import OrderNotFound
from app.orders.models import Order
from app.users.models import Customer, Provider
from app.utils import image_manager
from app.utils.image_manager import ImageManager
from app.utils.path_manager import path_manager


class ChatCrudClass:

    async def create_user_room(self, create_data: CreateUserRoomSchema):
        chat_id = await self.create_chat(create_data.order_id, create_data.offer_id)
        added_users = await self.add_user_to_chat([create_data.customer_id, create_data.provider_id], chat_id)
        return ChatOutSchema(chat_id=chat_id, users=added_users)

    @staticmethod
    async def create_chat(order_id: int, offer_id: int):
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)

            if order is None:
                raise OrderNotFound(detail=f'Order <{order_id}> not found')

            chat = Chat(order_id=order_id, offer_id=offer_id)
            order.chats.update({offer_id: chat})
            session.add(chat)
            await session.commit()
            await session.refresh(order)
            return chat.id

    @staticmethod
    async def add_user_to_chat(users_id_list: List[str], chat_id: int) -> List[str]:
        added_users: List[str] = list()
        async with Postgres().get_session() as session:
            for user_id in users_id_list:
                if user_id[0] == 'c':
                    user = await session.get(Customer, user_id)
                elif user_id[0] == 'p':
                    user = await session.get(Provider, user_id)
                else:
                    raise AccessDenied(detail=f"Unknown user role for id <{user_id}>")

                if user is None:
                    pass
                else:
                    member = ChatMember(chat_id=chat_id, user_id=user_id)
                    session.add(member)
                    added_users.append(member.user_id)
            await session.commit()
            return added_users

    async def remove_user_from_chat(self, user_id: str, chat_id: int):
        pass

    @staticmethod
    async def user_in_chat(chat_id: int, user_id: str):
        async with Postgres().get_session() as session:
            chat: Chat = await session.get(Chat, chat_id)
            if chat is None:
                return False

            if user_id[0] == 'c':
                user: Customer = await session.get(Customer, user_id)
            elif user_id[0] == 'p':
                user: Provider = await session.get(Provider, user_id)
            else:
                raise AccessDenied(detail=f"Unknown user role for id <{user_id}>")

            if user is None:
                return False
            members = [user.uid for members in chat.members if user.uid == members.user_id]
            return user.uid in [user.uid for members in chat.members if user.uid == members.user_id]

    async def save_message(self, user_id: str, message_data: SaveMessageSchema,
                           files: List[UploadFile] = None, is_service: bool = False) -> MessageOutSchema | None:

        if not await self.user_in_chat(message_data.chat_id, user_id):
            raise UserNotInChat(detail="User not found in chat")

        async with Postgres().get_session() as session:
            try:
                chat: Chat = await session.get(Chat, message_data.chat_id)
                if files and message_data.body is not None:
                    message_type = MessageType.MULTIDATA
                elif files and message_data.body is None:
                    message_type = MessageType.FILE
                else:
                    message_type = MessageType.TEXT

                message_data = message_data.dict()

                if is_service:
                    message_data.update({"is_service": True})

                message = Message(**message_data, user_id=user_id, type=message_type)
                chat.messages.append(message)

                session.add(chat)
                await session.commit()
                await session.refresh(message)
                await session.refresh(chat)
            except exc.DatabaseError:
                await session.rollback()

        if files:
            await self.save_message_files(chat_id=chat.id, message_id=message.id, files=files)

        contents = await self.get_message_content(message_id=message.id)

        chat_channels = [f"personal:#{member.user_id}" for member in chat.members]

        dict_contents = [content.dict() for content in contents]

        data = {"new_message": {
            "chat_id": chat.id,
            "id": message.id,
            "contents": dict_contents,
            "user_id": user_id,
            "is_service": message.is_service,
            "is_view": message.is_view,
            "body": message.body,
            "type": message.type,
            "reply_to": message.reply_to,
            "created_at": str(message.created_at),
            "order_id": chat.order_id,
            "offer_id": chat.offer_id

        }}
        await centrifugo.broadcast(channels=chat_channels, data=data, skip_history=True)
        return MessageOutSchema(**message.__dict__, contents=contents)

        # for member in chat.members:  # real time notification
        #    if member.user_id != message_data.user_id:
        #        await self.notify(order=order, user_id=member.user_id)

    @staticmethod
    async def read_message(data: ReadMessageSchema, user_id):
        query = update(Message).where(Message.id == data.message_id).values(is_view=True)

        async with Postgres().get_session() as session:
            chat = await session.get(Chat, data.chat_id)
            chat_members = [member.user_id for member in chat.members]

            if user_id not in chat_members:
                raise AccessDenied(detail=f"User not found in chat {data.chat_id}")

            if chat is None:
                raise ChatNotFound(detail=f"Chat <{data.chat_id}> not found")
            message = await session.get(Message, data.message_id)
            if message is None:
                raise MessageNotFound(detail=f"Message {data.message_id} not found")

            if message.user_id == user_id:
                raise Exception("You can't read your message")
            data = {
                "read_message": {
                    "chat_id": chat.id,
                    "message_id": message.id
                }
            }

            await centrifugo.publish(channel="personal", chat_id=f"#{message.user_id}", data=data,skip_history=True)
            await session.execute(query)
            await session.commit()

    @staticmethod
    async def get_unread_message_count(chat_id: int, user_id: str) -> UnreadCountSchema:
        query = select(Message).where(Message.chat_id == chat_id, Message.is_view is False, Message.user_id != user_id, Message.is_service == False)
        async with Postgres().get_session() as session:
            result = await session.execute(query)
            result = result.all()
            return UnreadCountSchema(count=len(result)) if result else UnreadCountSchema(count=0)

    async def save_message_files(self, chat_id: int, message_id: int, files: List[UploadFile]):
        files_list = []
        paths_list = []

        image_manager = ImageManager()

        async with Postgres().get_session() as session:
            for file in files:
                ext = file.filename.split(".")[-1].lower()
                server_path = await path_manager.get_chat_path(chat_id)
                if ext in ['jpeg', 'jpg', 'png']:
                    is_photo = True
                    chat_file = await image_manager.resize_many_photos(file=file, sizes=[0], compress=True)
                    path = server_path + file.filename.replace(" ", "_")
                    files_list.append(chat_file[0])
                    paths_list.append(path)
                else:
                    is_photo = False
                    path = server_path + file.filename.replace(" ", "_")
                    file.file.seek(0)
                    files_list.append(file.file)
                    paths_list.append(path)

                db_file = MessageFile(message_id=message_id, file_name=file.filename, path=path, is_photo=is_photo)
                session.add(db_file)

            await session.commit()

        await s3.upload(files=files_list, paths=paths_list)

    async def get_message_content(self, message_id: int) -> List[MessageContentSchema]:
        resp_list = []
        async with Postgres().get_session() as session:
            message: Message = await session.get(Message, message_id)

            for content in message.content:
                resp_list.append(MessageContentSchema(**content.__dict__))

        return resp_list

    @staticmethod
    async def get_order_chat_history(
            order_id: int, offer_id: int, page: int, page_size: int, user_id
    ) -> List[MessageOutSchema]:
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if order is None:
                raise OrderNotFound(detail=f'Order <{order_id}> not found')
            if user_id not in (order.user_id, order.provider_id):
                if user_id not in [offer.owner_id for offer in order.offers]:
                    raise AccessDenied(detail="You do not have access to this chat history")

            chat = order.chats.get(offer_id, None) if len(order.chats) > 0 else None
            if chat is None:
                raise ChatNotFound(detail="Chat not found")

            query = select(Message).where(Message.chat_id == chat.id)
            query = query.order_by(Message.created_at.desc())

            if page_size:
                query = query.limit(page_size)
            if page:
                query = query.offset(page * page_size)

            result = await session.execute(query)
            chat_messages = result.unique()

            message_list = list()
            for message in chat_messages:
                message = message[0]
                contents = [MessageContentSchema(**content.__dict__) for content in message.content]
                if len(contents) == 0:
                    contents = None
                message = MessageOutSchema(**message.__dict__, contents=contents)
                message_list.append(message)
            return message_list

    @staticmethod
    async def get_order_chat_info(order_id: int, offer_id: int) -> ChatOutSchema:
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if order is None:
                raise OrderNotFound(detail=f'Order <{order_id}> not found')

            chat = order.chats.get(offer_id, None) if len(order.chats) > 0 else None
            if chat is None:
                raise ChatNotFound(detail="Chat not found")

            return ChatOutSchema(chat_id=chat.id, users=[member.user_id for member in chat.members])

    async def get_message(self, chat_id: int, message_id: int, user_id: str) -> MessageOutSchema:
        query = select(Message).where(Message.id == message_id)

        async with Postgres().get_session() as session:
            chat = await session.get(Chat, chat_id)
            if chat is None:
                raise ChatNotFound(detail=f"Chat <{chat_id}> not found")

            chat_members = [member.user_id for member in chat.members]
            if user_id not in chat_members:
                raise AccessDenied(detail=f"User not found in chat {chat_id}")

            result = await session.execute(query)
            message = result.first()
            contents = [MessageContentSchema(**content.__dict__) for content in message[0].content]
            if len(contents) == 0:
                contents = None
            message = MessageOutSchema(**message[0].__dict__, contents=contents)

            return message


ChatCrud = ChatCrudClass()
