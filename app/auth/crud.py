import uuid
from typing import Union

from pydantic import EmailStr
from sqlalchemy import select, or_, update
from sqlalchemy.exc import IntegrityError

from app.auth.exceptions import UserAlreadyExist, UserNotFoundError, UserVerifyError, IncorrectPassword
from app.auth.schemas import CreateUserSchema
from app.banks.crud import BankCrud
from app.database.postgres import Postgres
from app.firms.crud import FirmCrud
from app.notifications.crud import notify
from app.users.models import Customer, Provider
from app.utils.security import Security, security


class Auth:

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

    async def get_user(self, login) -> Union[Customer, Provider, None]:
        async with Postgres().get_session() as session:
            query = select(self.User).filter(or_(
                self.User.email == login,
                self.User.phone_number == login, self.User.uid == login))
            result = await session.execute(query)
            user = result.first()
            return user[0] if user else None

    async def create(self, create_data: CreateUserSchema) -> None:
        hash_password = await Security().hash_password(create_data.password)

        if self.site_role == 'customer':
            prefix = 'c-'
            self.User = Customer
        elif self.site_role == 'provider':
            prefix = 'p-'
        else:
            raise AttributeError("Bad site role")

        user = self.User(uid=prefix + str(uuid.uuid4()),
                         email=create_data.email,
                         phone_number=create_data.phone_number,
                         full_name=create_data.full_name,
                         hash_password=hash_password)

        async with Postgres().get_session() as session:
            try:

                session.add(user)

                await session.commit()
                await session.refresh(user)

                code = await security.encrypt_verification_code(
                    user_id=user.uid,
                    email=create_data.email,
                    site_role=self.site_role
                )

                try:

                    await notify.send_verification_code(code=code, site_role=self.site_role,
                                                        firs_name=user.full_name, email=create_data.email)
                except Exception:
                    await session.rollback()
                    raise

            except IntegrityError as e:
                await session.rollback()

                if 'email' in e.args[0]:
                    raise UserAlreadyExist(detail=f"Key (email)=({create_data.email}) already exists",
                                           code=409)
                elif 'phone' in e.args[0]:
                    raise UserAlreadyExist(detail=f"Key (phone_number)=({create_data.phone_number}) already exists",
                                           code=409)
                else:
                    raise Exception(e.args[0])

        if create_data.firm:
            firm = await FirmCrud.create(user_id=user.uid, data=create_data.firm)
            if create_data.bank:
                await BankCrud.create(firm_id=firm.fid, user_id=user.uid, data=create_data.bank)

    async def check_password(self, login: str, password: str) -> str:
        user = await self.get_user(login)
        if user is None:
            raise UserNotFoundError(detail=f"User, login: <{login}> - not found")

        if not user.verified_at:
            raise UserVerifyError(detail="The user is not authorized")

        password_status = await security.verify_password(password=password, hash_str=user.hash_password)

        if password_status is False:
            raise IncorrectPassword(detail="Incorrect user password")

        return user.uid

    async def send_reset_password_code(self, email: EmailStr):
        user = await self.get_user(email)
        if user is None:
            raise UserNotFoundError(detail=f"User, email: <{email}> - not found")

        code = await security.encrypt_verification_code(
            user_id=user.uid,
            email=email,
            site_role=self.site_role
        )
        await notify.send_reset_password_code(code=code, site_role=self.site_role, firs_name=user.full_name,
                                              email=email)

    async def send_verify_code_email(self, email: EmailStr):
        user = await self.get_user(email)
        if user is None:
            raise UserNotFoundError(detail=f"User, email: <{email}> - not found")

        code = await security.encrypt_verification_code(
            user_id=user.uid,
            email=email,
            site_role=self.site_role
        )
        await notify.send_verification_code(code=code, site_role=self.site_role, firs_name=user.full_name, email=email)

    async def verify_email(self, token: str) -> None:

        data = await Security().decrypt_verification_code(token)

        stmt = (
            update(self.User).
            where(self.User.uid == data.user_id).
            values({"email_verified_at": True, "verified_at": True})
        )

        async with Postgres().get_session() as session:
            user = await session.get(self.User, data.user_id)
            if user is None:
                raise UserNotFoundError(detail=f"User not found")

            try:
                await session.execute(stmt)
                await session.commit()
            except IntegrityError:
                await session.rollback()

    async def reset_password(self, token: str, new_password: str):
        data = await security.decrypt_verification_code(token)
        hash_password = await security.hash_password(new_password)

        stmt = (
            update(self.User).
            where(self.User.uid == data.user_id).
            values({"hash_password": hash_password})
        )
        async with Postgres().get_session() as session:
            user = await session.get(self.User, data.user_id)
            if user is None:
                raise UserNotFoundError(detail="User Not found or bad reset token data")
            try:
                await session.execute(stmt)
                await session.commit()
            except IntegrityError:
                await session.rollback()
