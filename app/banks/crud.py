from typing import List

from sqlalchemy import exc, delete, update, select

from app.banks.exceptions import BankNotFound, BadCreateData, AccessDenied
from app.banks.models import Bank
from app.banks.schemas import CreateBankSchema, BankResponseSchema, UpdateBankSchema
from app.connectors.da_data import da_data
from app.connectors.exceptions import BadRasSchet
from app.database.postgres import Postgres
from app.firms.exceptions import FirmNotFound
from app.firms.models import Firm


class BankCrudClass:

    @staticmethod
    async def create(firm_id: str, user_id: str, data: CreateBankSchema):

        if data is None:
            raise BadCreateData(detail="Invalid data")

        try:
            data = await da_data.get_bank_info(bic=data.bic, ras_schet=data.ras_schet, organization_data=data.dict())
        except BadRasSchet as e:
            raise BadCreateData(detail="Invalid checking account")

        if data.get("currency_type") != "RUB":
            raise Exception(f"Invalid currency_type <{data.get('currency_type')}>")

        bank = Bank(**data, fid=str(firm_id))

        async with Postgres().get_session() as session:
            firm = await session.get(Firm, firm_id)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{firm_id}> not found")

            if firm.uid != user_id:
                raise AccessDenied(detail=f"Access denied")

            firm.banks[data.get('currency_type')] = bank

            try:
                session.add(firm)
                await session.commit()
                await session.refresh(bank)
                return BankResponseSchema(**bank.__dict__)

            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def update(bank_id: int, user_id: str, data: UpdateBankSchema):

        update_data = dict()
        for key, value in data.dict().items():
            if value is not None:
                update_data[key] = value

        stmt = (
            update(Bank).
            where(Bank.id == bank_id).
            values(update_data)
        )

        async with Postgres().get_session() as session:
            bank = await session.get(Bank, bank_id)
            if bank is None:
                raise BankNotFound(detail=f"Bank <{bank_id}> not found")
            firm = await session.get(Firm, bank.fid)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{bank.fid}> not found")

            if firm.uid != user_id:
                raise AccessDenied(detail=f"Access denied")

            try:
                await session.execute(stmt)
                await session.commit()
                bank = await session.get(Bank, bank_id)
                return BankResponseSchema(**bank.__dict__)
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def delete(bank_id: int, user_id: str) -> BankResponseSchema:
        async with Postgres().get_session() as session:
            bank = await session.get(Bank, bank_id)
            if bank is None:
                raise BankNotFound(detail=f"Bank <{bank_id}> not found")

            firm = await session.get(Firm, bank.fid)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{bank.fid}> not found")

            if firm.uid != user_id:
                raise AccessDenied(detail=f"Access denied")

            try:
                stmt = delete(Bank).where(Bank.id == bank_id)
                await session.execute(stmt)
                await session.commit()
                return BankResponseSchema(**bank.__dict__)
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def get_firm_bank(firm_id: str) -> List[BankResponseSchema]:
        stmt = (
            select(Bank).
            where(Bank.fid == str(firm_id))
        )

        async with Postgres().get_session() as session:
            try:
                result = await session.execute(stmt)
                banks = result.all()
                resp_list = list()

                for bank in banks:
                    bank = BankResponseSchema(**bank[0].__dict__)
                    resp_list.append(bank)

                return resp_list

            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def get_bank_by_id(bank_id: int) -> BankResponseSchema:
        async with Postgres().get_session() as session:
            bank = await session.get(Bank, bank_id)
            if bank is None:
                raise BankNotFound(detail=f"Bank <{bank_id}> not found")
            return BankResponseSchema(**bank.__dict__)


BankCrud = BankCrudClass()
