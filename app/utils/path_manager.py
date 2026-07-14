import hashlib
from typing import Union


class PathManager:
    user_folder_name = "users"
    order_folder_name = "orders"
    chat_folder_name = "chats"

    @classmethod
    async def _hash(cls, data: Union[int, str]):
        return hashlib.blake2b(str(data).encode(), digest_size=15).hexdigest()

    async def get_users_path(self):
        return await self._hash(self.user_folder_name)

    async def get_chats_path(self):
        return await self._hash(self.chat_folder_name)

    async def get_user_path(self, user_id: int) -> str:
        users_path = await self.get_users_path()
        return "{users_path}/{hash_user_id}/".format(users_path=users_path, hash_user_id=await self._hash(user_id))

    async def get_chat_path(self, chat_id: int) -> str:
        chats_path = await self.get_chats_path()
        return "{chats_path}/{hash_chat_id}/".format(chats_path=chats_path, hash_chat_id=await self._hash(chat_id))

    async def get_chat_message_id(self, chat_id: int, message_id: int) -> str:
        chat_path = await self.get_chat_path(chat_id)
        return "{chat_path}/{hash_message_id}/".format(chat_path=chat_path, hash_message_id=await self._hash(message_id))

    async def get_orders_path(self):
        return await self._hash(self.order_folder_name)

    async def get_order_path(self, order_id: int):
        orders_path = await self.get_orders_path()
        return "{orders_path}/{hash_order_id}/".format(orders_path=orders_path, hash_order_id=await self._hash(order_id))

    async def get_order_documents_path(self, order_id: int):
        order_path = await self.get_order_path(order_id)
        return "{order_path}/{hash_documents}/".format(order_path=order_path, hash_documents=await self._hash("doc"))

    async def get_order_templates_path(self, order_id: int):
        order_path = await self.get_order_path(order_id)
        return "{order_path}/{hash_templates}/".format(order_path=order_path, hash_templates=await self._hash("tmpl"))

    async def get_order_images_path(self, order_id: int):
        order_path = await self.get_order_path(order_id)
        return "{order_path}/{hash_images}".format(order_path=order_path, hash_images=await self._hash("images"))


path_manager = PathManager()
