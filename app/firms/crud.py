import uuid
from typing import List

from sqlalchemy import exc, delete, update, select

from app.connectors.da_data import da_data
from app.database.postgres import Postgres
from app.firms.exceptions import FirmNotFound, BadCreateData, AccessDenied
from app.firms.models import Firm
from app.firms.schemas import CreateFirmSchema, FirmResponseSchema, UpdateFirmSchema


class FirmCrudClass:

    @staticmethod
    async def create(user_id: str, data: CreateFirmSchema):

        if data.inn is None:
            raise BadCreateData(detail="Invalid INN")
        if data.address_same:
            data.address_fact = data.address_jur

        data = await da_data.get_org_info(inn=data.inn, organization_data=data.dict())

        firm = Firm(**data, uid=user_id, fid=str(uuid.uuid4()))

        async with Postgres().get_session() as session:
            try:
                session.add(firm)
                await session.commit()
                await session.refresh(firm)
                return FirmResponseSchema(**firm.__dict__)

            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def delete(firm_id: str, user_id: str) -> FirmResponseSchema:
        stmt = (delete(Firm).where(Firm.fid == str(firm_id)))

        async with Postgres().get_session() as session:
            firm = await session.get(Firm, firm_id)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{firm_id}> not found")
            if firm.uid != user_id:
                raise AccessDenied(detail="Access denied")

            try:
                await session.execute(stmt)
                await session.commit()
                return FirmResponseSchema(**firm.__dict__)
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def verify_firm(firm_id: str) -> FirmResponseSchema | None:
        stmt = (
            update(Firm).
            where(Firm.fid == firm_id).
            values({"is_active": True})
        )
        async with Postgres().get_session() as session:
            firm = await session.get(Firm, firm_id)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{firm_id}> not found")
            try:
                await session.execute(stmt)
                await session.commit()
                return FirmResponseSchema(**firm.__dict__)
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def update(firm_id: str, user_id: str, data: UpdateFirmSchema) -> FirmResponseSchema | None:

        update_data = dict()

        for key, value in data.dict().items():
            if value is not None:
                update_data[key] = value

        if 'inn' in update_data:  # TODO Тут отправка на верификацию
            update_data.update({"is_active": False})

        stmt = (
            update(Firm).
            where(Firm.fid == firm_id).
            values(update_data)
        )

        async with Postgres().get_session() as session:
            firm = await session.get(Firm, firm_id)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{firm_id}> not found")
            if firm.uid != user_id:
                raise AccessDenied(detail="Access denied")

            try:
                await session.execute(stmt)
                await session.commit()
                firm = await session.get(Firm, firm_id)
                return FirmResponseSchema(**firm.__dict__)
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def get_firm(firm_id: str) -> FirmResponseSchema | None:
        async with Postgres().get_session() as session:
            firm = await session.get(Firm, firm_id)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{firm_id}> not found")
        return FirmResponseSchema(**firm.__dict__)

    @staticmethod
    async def get_user_firms(user_id: str) -> List[FirmResponseSchema | None]:
        stmt = (
            select(Firm).
            where(Firm.uid == str(user_id))
        )

        async with Postgres().get_session() as session:
            try:
                result = await session.execute(stmt)
                firms = result.unique()
                resp_list = list()
                for firm in firms:
                    firm = FirmResponseSchema(**firm[0].__dict__)
                    resp_list.append(firm)

                return resp_list
            except exc.IntegrityError:
                await session.rollback()


FirmCrud = FirmCrudClass()
