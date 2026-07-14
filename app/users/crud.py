from datetime import datetime
from typing import Union

from fastapi import UploadFile
from sqlalchemy import update, select, or_
from sqlalchemy.exc import IntegrityError

from app.database.object_storage import s3
from app.database.postgres import Postgres
from app.users.exceptions import BadUpdateData, UserAlreadyExist, UserNotFoundError, AvatarNotFound
from app.users.models import Customer, Provider
from app.users.schemas import UserResponseSchema, UpdateUserSchema
from app.utils.image_manager import ImageManager
from app.utils.path_manager import path_manager
from app.utils.security import security


class UserCrud:
    def __init__(self, site_role: str):
        self.site_role = None
        self.User: Union[Customer, Provider, None] = None
        self.init_user(site_role)

    def init_user(self, site_role):
        self.site_role = site_role

        if site_role == "customer":
            self.User = Customer
        elif site_role == "provider":
            self.User = Provider

    async def get_user(self, login) -> Union[UserResponseSchema]:
        async with Postgres().get_session() as session:
            query = select(self.User).filter(or_(
                self.User.email == login,
                self.User.phone_number == login, self.User.uid == login))
            result = await session.execute(query)
            user = result.first()
            if user:
                return UserResponseSchema(**user[0].__dict__)
            else:
                raise UserNotFoundError(detail=f"User <{login}> not found")

    async def check_active_user(self, email: str, phone_number: str):
        query = select(self.User).filter(or_(self.User.phone_number == phone_number, self.User.email == email))
        async with Postgres().get_session() as session:

            result = await session.execute(query)
            user = result.first()

            if user is None:
                return False
            else:
                return True

    async def delete(self):
        pass

    async def set_online(self, user_id, is_online: bool):
        stmt = (
            update(self.User).
            where(self.User.uid == user_id).
            values({"is_online": is_online})
        )

        async with Postgres().get_session() as session:
            try:
                await session.execute(stmt)
                await session.commit()
            except IntegrityError:
                await session.rollback()

    async def get_user_pic(self, user_id: str) -> str:
        async with Postgres().get_session() as session:
            user: Customer = await session.get(self.User, user_id)
            if user is None:
                raise UserNotFoundError(detail=f"User <{user_id}> not found")

            if user.avatar_path is None:
                raise AvatarNotFound(detail="Avatar not found")

            return user.avatar_path

    async def update(self, user_id: str, data: UpdateUserSchema) -> UserResponseSchema | None:
        update_data = dict()

        if data.full_name:
            update_data.update({"full_name": data.full_name})
        if data.phone_number:
            update_data.update({"phone_number": data.phone_number, "phone_verified_at": False})
        if data.email:
            update_data.update({"email": data.email, "email_verified_at": False})
        if data.password:
            hash_password = await security.hash_password(data.password)
            update_data.update({"hash_password": hash_password})

        if len(update_data) == 0:
            raise BadUpdateData(detail="Update data not found")

        stmt = (
            update(self.User).
            where(self.User.uid == user_id).
            values(update_data)
        )

        async with Postgres().get_session() as session:
            try:
                await session.execute(stmt)
                await session.commit()
                user = await session.get(self.User, user_id)
                return UserResponseSchema(**user.__dict__)
            except IntegrityError as e:
                await session.rollback()

                if 'email' in e.args[0]:
                    raise UserAlreadyExist(detail=f"Key (email)=({data.email}) already exists")
                else:
                    raise UserAlreadyExist(detail=f"Key (phone_number)=({data.phone_number}) already exists")

    async def upload_avatar(self, file: UploadFile, user_id: str):
        user_path = await path_manager.get_user_path(user_id)
        timestamp = datetime.now().timestamp()
        file_name = str(timestamp).replace(".", "")
        path = user_path + file_name + '_{size}_' + '.' + file.filename.split('.')[-1].lower()
        sizes = [40, 160, 640]
        image_manager = ImageManager()

        async with Postgres().get_session() as session:
            user = await session.get(self.User, user_id)
            user.avatar_path = path
            session.add(user)
            await session.commit()

        files_dict = await image_manager.resize_many_photos(file=file, sizes=sizes, compress=False)

        paths = []
        files = []
        for size in sizes:
            files.append(files_dict.get(size))
            paths.append(path.format(size=size))

        await s3.upload(files=files, paths=paths)

