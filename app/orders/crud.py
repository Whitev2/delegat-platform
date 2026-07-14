import random
from typing import List, Union

from fastapi import UploadFile
from sqlalchemy import exc, delete, update, select

from app.centrifugo.crud import centrifugo
from app.database.postgres import Postgres
from app.firms.models import Firm
from app.notifications.crud import notify
from app.offers.models import Offer
from app.orders.exceptions import OrderNotFound, AccessDenied
from app.orders.files.document_crud import OrderDocumentCrud
from app.orders.files.models import OrderDocument, FileType
from app.orders.models import Order, OrderType, OrderStatus, AdditionalServiceType
from app.orders.schemas import CreateCostCalculationOrderSchema, CreateDeliveryOrderSchema, \
    CreateSearchOrderSchema, OrderDeliveryResponseSchema, OrderCostCalculationResponseSchema, \
    OrderSearchResponseSchema, \
    UpdateOrderCostCalculationSchema, UpdateOrderSearchSchema, UpdateOrderDeliverySchema, UpdateOrderStatusSchema, \
    OrderBaseSchema, OrderDeliveryPreResponseSchema, SearchManagerSchema, RequisitesSchema, RequisitesBankSchema, \
    RequisitesFirmSchema, RequisitesUserSchema
from app.users.models import Customer


class OrderCrudClass:

    @classmethod
    async def _get_order_by_id(cls, order_id: int) -> Order | None:
        async with Postgres().get_session() as session:
            return await session.get(Order, order_id)

    async def manager_search(self, data: SearchManagerSchema):
        await notify.manager_search(data=data)

    async def get_requisites(self, user_id, order_id):
        order = await self._get_order_by_id(order_id)
        if order is None:
            raise OrderNotFound(detail=f"Order, <{order_id}> not found")

        if user_id in (order.provider_id, order.user_id):
            firm_id = order.firm_id
            customer_id = order.user_id

            async with Postgres().get_session() as session:
                customer_firm: Firm = await session.get(Firm, firm_id)
                customer_bank = customer_firm.banks.get("RUB")
                customer: Customer = await session.get(Customer, customer_id)

                return RequisitesSchema(user=RequisitesUserSchema(**customer.__dict__), firm=RequisitesFirmSchema(**customer_firm.__dict__), bank=RequisitesBankSchema(**customer_bank.__dict__))

        return RequisitesSchema(user=None, firm=None, bank=None)


    @staticmethod
    async def create(
            user_id: str,
            data: Union[CreateCostCalculationOrderSchema, CreateDeliveryOrderSchema, CreateSearchOrderSchema],
            order_type: OrderType,
            files: List[UploadFile] = None,
            packing_list: UploadFile = None,
            invoice: UploadFile = None,
    ) -> Union[OrderDeliveryResponseSchema, OrderCostCalculationResponseSchema, OrderSearchResponseSchema]:

        try:
            additional_services = [additional_service.value for additional_service in data.additional_services]
            data.additional_services = additional_services
            data.delivery_type = data.delivery_type.value

        except AttributeError:
            pass

        async with Postgres().get_session() as session:

            flag = True
            while flag:
                rand_id = random.randint(100000001, 999999999)
                query = select(Order).where(Order.rand_id == rand_id)
                result = await session.execute(query)

                if result.scalar() is None:
                    flag = False

            order = Order(**data.dict(), user_id=user_id, type=order_type.value,
                          rand_id=rand_id)

            documents = OrderDocument(order_id=order.id)
            document_crud: OrderDocumentCrud = OrderDocumentCrud()

            try:
                firm = await session.get(Firm, data.firm_id)
                if firm is None:
                    raise Exception("Firm not found")

                session.add(order)
                session.add(documents)
                await session.commit()
                await session.refresh(order)

                user: Customer = await session.get(Customer, user_id)

                if order_type == OrderType.DELIVERY:
                    order = OrderDeliveryResponseSchema(**order.__dict__)
                elif order_type == OrderType.COST:
                    order = OrderCostCalculationResponseSchema(**order.__dict__)
                    await notify.calculation(data=order, order_id=order.id, user_fullname=user.full_name, user_email=user.email, user_phone=user.phone_number)
                elif order_type == OrderType.SEARCH:
                    order = OrderSearchResponseSchema(**order.__dict__)
                    await notify.product_search(data=order, order_id=order.id, user_fullname=user.full_name, user_email=user.email, user_phone=user.phone_number)

            except exc.IntegrityError:
                await session.rollback()

        if files:
            await document_crud.add_images(order_id=order.id, files=files)

        if invoice:
            await document_crud.add_document(order_id=order.id, file_type=FileType.ORDER_INVOICE, file=invoice,
                                             user_id=user_id)
        if packing_list:
            await document_crud.add_document(order_id=order.id, file_type=FileType.ORDER_PACKING_LIST,
                                             file=packing_list, user_id=user_id)

        await document_crud.upload()

        return order

    async def update(self, user_id: str, order_id: int, data: Union[
        UpdateOrderCostCalculationSchema, UpdateOrderSearchSchema, UpdateOrderDeliverySchema, UpdateOrderStatusSchema]):
        order = await self._get_order_by_id(order_id)

        if order is None:
            raise OrderNotFound(detail=f"Order, <{order_id}> not found")

        if order.user_id != user_id:
            raise AccessDenied(detail="Access denied")

        update_dict = {}

        for key, item in data.dict().items():
            if item != '' and item is not None and item != []:
                if key == "additional_services":
                    item = [v.value for v in item]

                if key == "delivery_type":
                    item = item.value

                update_dict.update({key: item})

        stmt = (
            update(Order).
            where(Order.id == order_id).
            values(update_dict)
        )

        async with Postgres().get_session() as session:
            try:
                status = update_dict.get("status", None)
                if status in ("in_progress".upper(), "completed".upper()) and order.provider_id:
                    offer_query = update(Offer).where(Offer.order_id == order_id,
                                                      Offer.owner_id == order.provider_id).values(
                        status=update_dict.get("status"))
                    await session.execute(offer_query)

                await session.execute(stmt)
                await session.commit()
                order = await session.get(Order, order_id)

                if status == "completed".upper():
                    data = {"close_order": {"order_id": order.id}}
                    await centrifugo.publish(channel="personal", chat_id=f"#{order.provider_id}", data=data)
                order = OrderBaseSchema(**order.__dict__)

                return order
            except exc.IntegrityError:
                await session.rollback()

    async def update_status(self, user_id: str, order_id: int, status: OrderStatus):

        data = UpdateOrderStatusSchema(status=status.name)

        order = await self.update(user_id, order_id, data)
        return order

    async def delete(self, order_id: int, user_id: str) -> OrderBaseSchema:
        order = await self._get_order_by_id(order_id)
        if order is None:
            raise OrderNotFound(detail=f"Order, <{order_id}> not found")

        if order.user_id != user_id:
            raise AccessDenied(detail="Access denied")

        stmt = (delete(Order).
                where(Order.id == order_id)
                )

        async with Postgres().get_session() as session:
            try:
                await session.execute(stmt)
                await session.commit()
                order = OrderBaseSchema(**order.__dict__)

                return order
            except exc.IntegrityError:
                await session.rollback()

    async def get_order_by_id(self, order_id: int, user_id: str):
        order = await self._get_order_by_id(order_id)
        if order is None:
            raise OrderNotFound(detail=f"Order, <{order_id}> not found")

        if user_id in (order.provider_id, order.user_id) and order.type == OrderType.DELIVERY:
            order = OrderDeliveryResponseSchema(**order.__dict__)
        elif order.type == OrderType.DELIVERY:
            order = OrderDeliveryPreResponseSchema(**order.__dict__)
        elif order.type == OrderType.COST:
            order = OrderCostCalculationResponseSchema(**order.__dict__)
        elif order.type == OrderType.SEARCH:
            order = OrderSearchResponseSchema(**order.__dict__)

        return order

    @staticmethod
    async def get_all_orders(
            user_id: str, status: OrderStatus = None, order_type: OrderType = None,
            owner_id: str = None,
            firm_id: str = None, first_new: bool = True,
            services: List[AdditionalServiceType] = None,
            page: int = 0, page_size: int = 10
    ) -> List[Union[OrderDeliveryResponseSchema, OrderCostCalculationResponseSchema, OrderSearchResponseSchema]]:
        """Поиск откликов без тех на которые уже откликнулся"""

        if status:
            query = select(Order).where(Order.status == status.name)
        else:
            query = select(Order)

        if order_type:
            query = query.filter(Order.type == order_type.value)

        if user_id[0] == 'p':
            query = select(Order).where(Order.status == OrderStatus.PUBLISHED.name,
                                        Order.type == OrderType.DELIVERY.value)

        if services:
            query = query.filter(Order.additional_services == services)

        if first_new:
            query = query.order_by(Order.id.desc())
        else:
            query = query.order_by(Order.id)

        if owner_id:
            query = query.filter(Order.user_id == owner_id)

        if firm_id:
            query = query.filter(Order.firm_id == firm_id)

        if page_size:
            query = query.limit(page_size)
        if page:
            query = query.offset(page * page_size)

        async with Postgres().get_session() as session:
            async with session.begin():
                orders = await session.execute(query)

                resp_list = []
                for order in orders.unique():
                    order = order[0]

                    user_offers = [offer.owner_id for offer in order.offers]

                    offers_count = len(user_offers)
                    unread_messages = 0
                    if order.chats:
                        for chat_id, chat_data in order.chats.items():
                            for message in chat_data.messages:

                                if message.is_view is False and message.user_id != user_id and message.is_service is False:
                                    unread_messages += 1

                    if user_id not in user_offers:
                        if user_id in (order.provider_id, order.user_id) and order.type == OrderType.DELIVERY.value:
                            order = OrderDeliveryResponseSchema(**order.__dict__, unread_messages=unread_messages,
                                                                offers_count=offers_count)
                        elif order.type == OrderType.DELIVERY.value:
                            order = OrderDeliveryPreResponseSchema(**order.__dict__, unread_messages=unread_messages,
                                                                   offers_count=offers_count)
                        elif order.type == OrderType.COST.value:
                            order = OrderCostCalculationResponseSchema(**order.__dict__)
                        elif order.type == OrderType.SEARCH.value:
                            order = OrderSearchResponseSchema(**order.__dict__)

                        resp_list.append(order)

            return resp_list


OrderCrud = OrderCrudClass()
