from typing import Union

from pydantic import BaseModel

from app.offers.models import OfferStatus
from app.reviews.schemas import GradeResponseSchema


class BaseOfferMessageSchema(BaseModel):
    message: str


class CreateOfferSchema(BaseModel):
    firm_id: str
    offer_message: str
    offer_price: float


class OfferResponseSchema(BaseModel):
    id: int

    status: Union[OfferStatus, str]

    order_id: int
    owner_id: str
    owner_name: Union[str, None]
    owner_avatar_path: Union[str, None]
    chat_id: Union[int, None] = None
    unread_message_count: Union[int, None] = None

    offer_message: Union[str, None]
    last_message: Union[str, None]
    offer_price: Union[float, None]
    user_review: Union[None, GradeResponseSchema]
