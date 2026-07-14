from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from starlette import status as http_status

from app.auth.current_user import require_customer, user_data
from app.auth.schemas import ValidateUserSchema
from app.offers.crud import OfferCrud
from app.offers.exceptions import OfferAlreadyExist, OfferNotFound
from app.offers.models import OfferStatus
from app.offers.schemas import OfferResponseSchema, BaseOfferMessageSchema, CreateOfferSchema
from app.orders.exceptions import OrderNotFound

router = APIRouter(
    tags=["Offers API"]
)


@router.get("/offers", response_model=List[OfferResponseSchema])
async def get_my_offers(status: Optional[OfferStatus] = None, page_size: int = 15, page: int = 10, user: ValidateUserSchema = Depends(user_data)) -> List[OfferResponseSchema]:
    """Все отклики на все заказы, поинт возвращает все отклики от пользователя

    status:

    "pending" - без подтверждения

    "in_progress" - Исполнителя выбрал заказчик

    "complete" - Заказ завершен

    "all" - все
    """
    return await OfferCrud.get_user_offers(user_id=user.user_id, status=status, page_size=page_size, page=page)


@router.post("/offer/send/{order_id}", responses={200: {"model": OfferResponseSchema,
                                                        "description": "Success"},
                                                  404: {"model": BaseOfferMessageSchema,
                                                        "description": "Not found"},
                                                  409: {"model": BaseOfferMessageSchema,
                                                        "description": "Already Exist"}

                                                  })
async def send_offer(order_id: int, create_data: CreateOfferSchema, user: ValidateUserSchema = Depends(user_data)) -> OfferResponseSchema:
    """Отправка предложения заказчику"""
    try:
        return await OfferCrud.create(user_id=user.user_id, order_id=order_id, create_data=create_data)
    except OrderNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
    except OfferAlreadyExist as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_409_CONFLICT)


@router.post("/order/{order_id}/offer/{offer_id}/select")
async def select_offer(order_id: int, offer_id: int, user: ValidateUserSchema = Depends(require_customer)) -> str:
    """Выбрать исполнителя"""

    return await OfferCrud.select_provider(user_id=user.user_id, order_id=order_id, offer_id=offer_id)


@router.get("/order/{order_id}/offers", response_model=List[OfferResponseSchema])
async def order_offers(order_id: int, user: ValidateUserSchema = Depends(require_customer)) -> List[OfferResponseSchema]:
    """

    Возвращает список предложений к заказу
    """

    return await OfferCrud.get_order_offers(order_id=order_id, user_id=user.user_id)


@router.get("/order/{order_id}/offer/user/{user_id}", responses={200: {"model": OfferResponseSchema,
                                                                       "description": "Success"},
                                                                 404: {"model": BaseOfferMessageSchema,
                                                                       "description": "Not found"}

                                                                 })
async def offer_from_user(order_id: int, user_id: str) -> OfferResponseSchema:
    """

    Возвращает ордер к заказу от пользователя
    """
    try:
        return await OfferCrud.get_offer_from_user(order_id=order_id, user_id=user_id)
    except OfferNotFound as e:
        raise HTTPException(detail=e.detail, status_code=http_status.HTTP_404_NOT_FOUND)
