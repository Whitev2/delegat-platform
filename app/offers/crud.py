from datetime import datetime
from typing import List

from sqlalchemy import exc, update, select

from app.banks.models import Bank
from app.centrifugo.crud import centrifugo
from app.chats.crud import ChatCrud
from app.chats.models import Chat
from app.chats.schemas import SaveMessageSchema
from app.database.object_storage import s3
from app.database.postgres import Postgres
from app.document_templates.crud import FileTemplate
from app.document_templates.schemas import Requisites
from app.firms.exceptions import FirmNotFound
from app.firms.models import Firm
from app.offers.exceptions import OfferAlreadyExist, OfferNotFound
from app.offers.models import Offer, OfferStatus
from app.offers.schemas import CreateOfferSchema, OfferResponseSchema
from app.orders.exceptions import OrderNotFound
from app.orders.files.models import OrderDocument
from app.orders.models import Order, OrderStatus
from app.orders.schemas import ProviderOrderResponseSchema, LastMessage
from app.reviews.crud import ReviewCrud
from app.reviews.schemas import ReviewUserSchema, GradeResponseSchema
from app.users.exceptions import UserNotFoundError
from app.users.models import Provider, Customer
from app.utils.path_manager import path_manager


class OfferCrudClass:

    @staticmethod
    async def create(user_id: str, order_id: int, create_data: CreateOfferSchema) -> OfferResponseSchema:

        async with Postgres().get_session() as session:
            order = await session.get(Order, order_id)
            order_owner = order.user_id
            order_name = order.name
            if order is None:
                raise OrderNotFound(detail=f'Order <{order_id}> not found')

            firm = await session.get(Firm, create_data.firm_id)
            if firm is None:
                raise FirmNotFound(detail=f"Firm <{create_data.firm_id}> not found")

            if firm.uid != user_id:
                raise Exception("Access Denied")
            for offer_in_order in order.offers:
                if user_id == offer_in_order.owner_id:
                    raise OfferAlreadyExist(detail='Offer already exist')

            try:
                offer = Offer(**create_data.dict(), owner_id=user_id, order_id=order_id)
                session.add(offer)
                await session.commit()
                await session.refresh(offer)
                user_review: GradeResponseSchema = await ReviewCrud.review_user_info(user_id=offer.owner_id)
                offer = OfferResponseSchema(**offer.__dict__, user_review=user_review)
                offer_dict = offer.dict()
                offer_dict.update({"order_name": order_name})
                data = {"new_offer": offer_dict}
                await centrifugo.publish(channel=f"personal", chat_id=f"#{order_owner}", data=data, skip_history=True)

                return offer
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def get_order_offers(order_id: int, user_id) -> List[OfferResponseSchema]:
        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if order is None:
                raise OrderNotFound(detail=f"Order <{order_id}> not found")

            offers: List[Offer] = order.offers

            resp_list = list()
            for offer in offers:
                chat_info = order.chats.get(offer.id)

                if chat_info:
                    # query = select(Message).where(Message.chat_id == chat.id)
                    # result = await session.execute(query)
                    # result = result.unique()
                    unread_count = 0
                    chat_id = chat_info.id

                    last_message = ""
                    for message in chat_info.messages:
                        last_message = message.body
                        if message.user_id != user_id and message.is_view is False and message.is_service is False:
                            unread_count += 1

                else:
                    chat_id = None
                    unread_count = None

                offer_owner: Provider = await session.get(Provider, offer.owner_id)
                owner_avatar_path = offer_owner.avatar_path.format(size="160") if offer_owner.avatar_path else None

                user_review: GradeResponseSchema = await ReviewCrud.review_user_info(user_id=offer_owner.uid)
                offer = OfferResponseSchema(**offer.__dict__,
                                            owner_name=offer_owner.full_name,
                                            owner_avatar_path=owner_avatar_path,
                                            chat_id=chat_id,
                                            last_message=last_message,
                                            unread_message_count=unread_count,
                                            user_review=user_review
                                            )

                resp_list.append(offer)

            return resp_list

    @staticmethod
    async def get_user_offers(user_id: str, page_size: int, page: int, status: OfferStatus = None) -> List[
        OfferResponseSchema]:

        if status:
            query = select(Offer).where(Offer.status == status.name)
        else:
            query = select(Offer)

        query = query.filter(Offer.owner_id == str(user_id))

        if page_size:
            query = query.limit(page_size)
        if page:
            query = query.offset(page * page_size)

        async with Postgres().get_session() as session:
            try:
                result = await session.execute(query)
                offers = result.unique()
                resp_list = list()
                for offer in offers:
                    offer = OfferResponseSchema(**offer[0].__dict__)
                    resp_list.append(offer)

                return resp_list

            except exc.IntegrityError:
                await session.rollback()

    async def create_templates(self, customer: Customer, provider: Provider, order: Order, offer: Offer):

        async with Postgres().get_session() as session:
            print(order.__dict__)
            print(offer.firm_id)
            customer_firm: Firm = await session.get(Firm, order.firm_id)
            provider_firm: Firm = await session.get(Firm, offer.firm_id)

            print(customer_firm.__dict__)
            print(provider_firm.__dict__)

            customer_bank: Bank = customer_firm.banks.get("RUB", None)
            provider_bank: Bank = provider_firm.banks.get("RUB", None)

            customer_data = Requisites(
                org_type=customer_firm.org_type,
                org_type_full=customer_firm.org_type,
                org_name=customer_firm.short_name,
                org_name_full=customer_firm.long_name,
                ogrn=customer_firm.ogrn,
                kpp=customer_firm.kpp,
                org_jur_address=customer_firm.address_jur,
                user_fullname=customer.full_name,
                user_number=customer.phone_number,
                user_email=customer.email,
                firm_number=customer_firm.phone_number,
                firm_email=customer_firm.email,
                bank_name=customer_bank.name if customer_bank else None,
                bank_bic=customer_bank.bic if customer_bank else None,
                ras_schet=customer_bank.ras_schet if customer_bank else None,
                kor_schet=customer_bank.kor_schet if customer_bank else None

            )

            provider_data = Requisites(
                org_type=provider_firm.org_type,
                org_type_full=provider_firm.org_type,
                org_name=provider_firm.short_name,
                org_name_full=provider_firm.long_name,
                ogrn=provider_firm.ogrn,
                kpp=provider_firm.kpp,
                org_jur_address=provider_firm.address_jur,
                user_fullname=provider.full_name,
                user_number=provider.phone_number,
                user_email=provider.email,
                firm_number=provider_firm.phone_number,
                firm_email=provider_firm.email,
                bank_name=provider_bank.name if provider_bank else None,
                bank_bic=provider_bank.bic if provider_bank else None,
                ras_schet=provider_bank.ras_schet if provider_bank else None,
                kor_schet=provider_bank.kor_schet if provider_bank else None

            )

            logistic_contract_date = datetime.now()

            file_client_logist_obj = await FileTemplate.create_logist_client(
                customer_data=customer_data,
                provider_data=provider_data,
                order_id=order.rand_id,
                contract_date=logistic_contract_date
            )

            file_client_logist_dop_obj = await FileTemplate.create_logist_client_dop(
                customer_data=customer_data,
                provider_data=provider_data,
                order_id=order.rand_id,
                contract_date=logistic_contract_date
            )
            file_client_logist_act_obj = await FileTemplate.create_logist_client_act(
                customer_data=customer_data,
                provider_data=provider_data,
                order_id=order.rand_id,
                contract_date=logistic_contract_date
            )

            file_client_broker_obj = await FileTemplate.create_broker_client(
                customer_data=customer_data,
                provider_data=provider_data,
                order_id=order.rand_id,
                contract_date=logistic_contract_date
            )

            file_client_broker_dop_obj = await FileTemplate.create_broker_client_dop(
                customer_data=customer_data,
                provider_data=provider_data,
                order_id=order.rand_id,
                contract_date=logistic_contract_date
            )
            file_client_broker_act_obj = await FileTemplate.create_broker_client_act(
                customer_data=customer_data,
                provider_data=provider_data,
                order_id=order.rand_id,
                contract_date=logistic_contract_date
            )

            server_path = await path_manager.get_order_templates_path(order_id=order.id)

            file_client_logist_path = server_path + f"logist_client_{order.id}.docx"
            file_client_logist_dop_path = server_path + f"logist_client_dop_{order.id}.docx"
            file_client_logist_act_path = server_path + f"logist_client_act_{order.id}.docx"

            file_client_broker_path = server_path + f"broker_client_{order.id}.docx"
            file_client_broker_dop_path = server_path + f"broker_client_dop_{order.id}.docx"
            file_client_broker_act_path = server_path + f"broker_client_act_{order.id}.docx"

            query = update(OrderDocument).where(OrderDocument.order_id == order.id).values(
                logistics_contract_template=file_client_logist_path,
                logistics_completion_certificate_template=file_client_logist_act_path,
                logistics_transportation_request_template=file_client_logist_dop_path,

                customs_customs_clearance_template=file_client_broker_path,
                customs_additional_agreement_template=file_client_broker_dop_path,
                customs_completion_certificate_template=file_client_broker_act_path

            )

            await s3.upload(files=[
                file_client_logist_obj,
                file_client_logist_dop_obj,
                file_client_logist_act_obj,

                file_client_broker_obj,
                file_client_broker_dop_obj,
                file_client_broker_act_obj
            ], paths=[
                file_client_logist_path,
                file_client_logist_dop_path,
                file_client_logist_act_path,

                file_client_broker_path,
                file_client_broker_dop_path,
                file_client_broker_act_path
            ])

            await session.execute(query)
            await session.commit()

    async def select_provider(self, user_id: str, order_id: int, offer_id: int):

        async with Postgres().get_session() as session:

            customer: Customer = await session.get(Customer, user_id)
            if customer is None:
                raise UserNotFoundError(detail="Customer Not found")

            offer: Offer = await session.get(Offer, offer_id)
            if offer is None:
                raise OfferNotFound(detail=f"Offer <{offer_id}> not found")

            provider: Provider = await session.get(Provider, offer.owner_id)

            order: Order = await session.get(Order, order_id)

            if order is None:
                raise OrderNotFound(detail="Order not found")

            stmt_order = (
                update(Order).
                where(Order.id == order_id).
                values({"status": OrderStatus.IN_PROGRESS.name, "provider_id": offer.owner_id})
            )
            stmt_offer = (
                update(Offer).
                where(Offer.owner_id == offer.owner_id, Offer.order_id == order_id).
                values({"status": OfferStatus.IN_PROGRESS.name})
            )

            chat = order.chats.get(offer.id)
            await self.create_templates(customer=customer, provider=provider, order=order, offer=offer)

            data = {"provider_selected": {"order_id": order.id, "offer_id": offer_id, "chat_id": chat.id, "order_name": order.name}}
            await centrifugo.publish(channel=f"personal", chat_id=f"#{provider.uid}", data=data, skip_history=True)

            chat_crud = ChatCrud

            customer_message = SaveMessageSchema(chat_id=chat.id, body="Вы выбрали исполнителя")
            provider_message = SaveMessageSchema(chat_id=chat.id, body="Вас выбрали исполнителем, обсудите детали в чате и загрузите необходимые документы")

            await chat_crud.save_message(user_id=order.user_id, message_data=customer_message, is_service=True)
            await chat_crud.save_message(user_id=offer.owner_id, message_data=provider_message, is_service=True)
            try:
                await session.execute(stmt_order)
                await session.execute(stmt_offer)
                await session.commit()
            except exc.IntegrityError:
                await session.rollback()

        return "OK"

    @staticmethod
    async def get_provider_orders(user_id, status: OfferStatus = None, firm_id: str = None, first_new: bool = True,
                                  page: int = 0, page_size: int = 10):

        """Отклики исполнителя"""

        if status:
            query = select(Offer).where(Offer.status == status.name, Offer.owner_id == user_id)
        else:
            query = select(Offer).where(Offer.owner_id == user_id)

        if first_new:
            query = query.order_by(Offer.id.desc())
        else:
            query = query.order_by(Offer.id)

        if page_size:
            query = query.limit(page_size)
        if page:
            query = query.offset(page * page_size)

        async with Postgres().get_session() as session:
            try:
                result = await session.execute(query)
                user_offers = result.all()

                resp_list = list()
                for offer in user_offers:
                    order = await session.get(Order, offer[0].order_id)

                    last_message = None
                    if len(order.chats) > 0:
                        chat: Chat = order.chats.get(offer[0].id, None)

                        if chat:
                            last_message = chat.messages[-1] if len(chat.messages) > 0 else None
                            if last_message:

                                message_owner_id = last_message.user_id
                                if message_owner_id[0] == "c":
                                    message_owner: Customer = await session.get(Customer, message_owner_id)
                                else:
                                    message_owner: Provider = await session.get(Provider, message_owner_id)

                                last_message = LastMessage(
                                    chat_id=last_message.chat_id,
                                    id=last_message.id,
                                    fullname=message_owner.full_name,
                                    avatar=message_owner.avatar_path.format(size=160) if message_owner.avatar_path else None,
                                    message=last_message.body,
                                    is_viewed=last_message.is_view,
                                    date=last_message.created_at
                                )

                    order = ProviderOrderResponseSchema(**order.__dict__,
                                                        offer_id=offer[0].id,
                                                        last_message=last_message
                                                        )
                    resp_list.append(order)
                return resp_list
            except exc.IntegrityError:
                await session.rollback()

    @staticmethod
    async def get_offer_from_user(order_id: int, user_id: str):

        async with Postgres().get_session() as session:
            order: Order = await session.get(Order, order_id)
            if order is None:
                raise OrderNotFound(detail=f'Order <{order_id}> not found')

            if user_id[0] == 'c':
                user: Customer = await session.get(Customer, user_id)
            else:
                user: Provider = await session.get(Provider, user_id)

            query = select(Offer).where(Offer.order_id == order_id, Offer.owner_id == user_id)

            result = await session.execute(query)
            offer = result.scalar()
            if offer:
                print(offer.__dict__)
                return OfferResponseSchema(**offer.__dict__, owner_name=user.full_name,
                                           owner_avatar_path=user.avatar_path.format(
                                               size=160) if user.avatar_path else None)
            else:
                raise OfferNotFound(detail=f'Offer from user <{user_id}> not found in order <{order_id}>')


OfferCrud = OfferCrudClass()
