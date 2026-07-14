import json
import datetime
from typing import List, Union, Optional

from pydantic import BaseModel, EmailStr

from app.orders.models import OrderStatus, OrderType, AdditionalServiceType, DeliveryType


class BaseOrderMessageSchema(BaseModel):
    message: str


class OrderBaseSchema(BaseModel):
    id: int
    user_id: str
    status: Union[str, OrderStatus]
    type: OrderType
    created_at: datetime.datetime


class CreateDeliveryOrderSchema(BaseModel):
    firm_id: str

    from_country: str
    from_city: str
    from_address: str

    #  Контакты представителя фабрики
    agent_fullname: str
    agent_phone_number: str
    agent_email: str

    to_country: str = "Россия"
    to_city: str

    name: str
    description: str
    amount: int

    # Дополнительные услуги
    additional_services: List[AdditionalServiceType]
    comment_for_service: Union[str, None]
    gross: Union[str, None]
    net: Union[str, None]
    cargo_volume: str
    date_of_cargo_readiness: datetime.date

    # Тип доставки
    delivery_type: DeliveryType

    @classmethod
    def __get_validators__(cls):
        yield cls.validate_to_json

    @classmethod
    def validate_to_json(cls, value):
        if isinstance(value, str):
            return cls(**json.loads(value))
        return value


class CreateSearchOrderSchema(BaseModel):
    name: str
    firm_id: str
    amount: Union[int, None]
    one_volume: Union[str, None]
    material: Union[str, None]
    color: Union[str, None]
    package: Union[bool, None]
    sample_for_replication: Union[bool, None]
    description: Union[str, None]
    is_logo: Union[bool, None]
    brand_name: Union[str, None]
    location_logo: Union[str, None]
    note: Union[str, None]

    @classmethod
    def __get_validators__(cls):
        yield cls.validate_to_json

    @classmethod
    def validate_to_json(cls, value):
        if isinstance(value, str):
            return cls(**json.loads(value))
        return value


class CreateCostCalculationOrderSchema(BaseModel):
    name: str
    firm_id: str
    from_country: Union[str, None]
    from_city: Union[str, None]
    to_country: Union[str, None] = "Россия"
    to_city: Union[str, None]
    description: Union[str, None]
    amount: Union[int, None]
    gross: Union[str, None]
    net: Union[str, None]
    cargo_volume: Union[str, None]
    additional_services: Union[List[AdditionalServiceType], None]
    comment_for_service: Union[str, None]
    delivery_type: Union[DeliveryType, None]

    @classmethod
    def __get_validators__(cls):
        yield cls.validate_to_json

    @classmethod
    def validate_to_json(cls, value):
        if isinstance(value, str):
            return cls(**json.loads(value))
        return value


class SearchManagerSchema(BaseModel):
    email: str
    fullname: str
    phone_number: str


class UpdateOrderDeliverySchema(BaseModel):
    from_country: Union[str, None]
    from_city: Union[str, None]
    from_address: Union[str, None]

    #  Контакты представителя фабрики
    agent_fullname: Union[str, None]
    agent_phone_number: Union[str, None]
    agent_email: Union[str, None]

    to_country: Union[str, None] = "Россия"
    to_city: Union[str, None]

    name: Union[str, None]
    description: Union[str, None]

    # Дополнительные услуги
    additional_services: Union[List[AdditionalServiceType], None]
    comment_for_service: Union[str, None]

    gross: Union[str, None]
    net: Union[str, None]
    cargo_volume: Union[str, None]
    date_of_cargo_readiness: Union[datetime.date, None]

    # Тип доставки
    delivery_type: Union[DeliveryType, None]


class UpdateOrderCostCalculationSchema(BaseModel):
    name: str
    from_country: Union[str, None]
    from_city: Union[str, None]
    to_country: Union[str, None] = "Россия"
    to_city: Union[str, None]
    description: Union[str, None]
    amount: Union[int, None]
    gross: Union[str, None]
    net: Union[str, None]
    cargo_volume: Union[str, None]
    additional_services: Union[List[AdditionalServiceType], None]
    comment_for_service: Union[str, None]
    delivery_type: Union[DeliveryType, None]


class UpdateOrderSearchSchema(BaseModel):
    name: str
    amount: Union[int, None]
    one_volume: Union[str, None]
    material: Union[str, None]
    color: Union[str, None]
    package: Union[bool, None]
    sample_for_replication: Union[bool, None]
    description: Union[str, None]
    is_logo: Union[bool, None]
    brand_name: Union[str, None]
    location_logo: Union[str, None]
    note: Union[str, None]


class UpdateOrderStatusSchema(BaseModel):
    status: Union[str]


class OrderSearchResponseSchema(CreateSearchOrderSchema):
    id: int
    rand_id: int
    user_id: str
    status: Union[OrderStatus, str]
    type: OrderType
    created_at: datetime.datetime


class OrderCostCalculationResponseSchema(CreateCostCalculationOrderSchema):
    id: int
    rand_id: int
    user_id: str
    status: Union[OrderStatus, str]
    type: OrderType
    created_at: datetime.datetime


class OrderDeliveryPreResponseSchema(BaseModel):
    id: int
    rand_id: int
    user_id: str
    provider_id: Union[str, None]
    firm_id: str

    status: Union[OrderStatus, str]

    from_country: str
    from_city: str
    amount: int
    unread_messages: Union[int, None]
    offers_count: Union[int, None]

    to_country: str = "Россия"
    to_city: str

    name: str
    description: str

    # Дополнительные услуги
    additional_services: List[Union[str, AdditionalServiceType]]
    comment_for_service: Union[str, None]
    gross: str
    net: str
    cargo_volume: str
    date_of_cargo_readiness: datetime.date

    # Тип доставки
    delivery_type: Union[DeliveryType, str]
    type: Union[OrderType, str]

    created_at: datetime.datetime


class OrderDeliveryResponseSchema(OrderDeliveryPreResponseSchema):
    from_address: Union[str, None]

    #  Контакты представителя фабрики
    agent_fullname: Union[str, None]
    agent_phone_number: Union[str, None]
    agent_email: Union[str, None]


class LastMessage(BaseModel):
    id: Union[int, None]
    chat_id: Union[int, None]
    fullname: Union[str, None]
    avatar: Union[str, None]
    message: Union[str, None]
    date: Union[datetime.datetime, None]
    is_viewed: Union[bool, None] = False


class ProviderOrderResponseSchema(BaseModel):
    id: int
    rand_id: int
    offer_id: int
    user_id: str
    status: Union[str, OrderStatus]

    additional_services: List[AdditionalServiceType]
    comment_for_service: Union[str, None]
    delivery_type: DeliveryType

    from_country: str
    from_city: str
    to_country: str
    to_city: str

    name: str
    created_at: datetime.datetime

    last_message: Union[LastMessage, None]


class RequisitesUserSchema(BaseModel):
    full_name: str
    email: str
    phone_number: str


class RequisitesFirmSchema(BaseModel):
    fid: Union[str, None]
    inn: Union[str, None]
    status: Union[str, None]
    kpp: Union[str, None]
    ogrn: Union[str, None]
    org_type: Union[str, None]
    long_name: Union[str, None]
    eng_name: Union[str, None]
    director_name: Union[str, None]
    eng_director_name: Union[str, None]
    director_post: Union[str, None]
    address_fact: Union[str, None]
    address_jur: Union[str, None]
    eng_address_jur: Union[str, None]
    is_ip: Union[bool, None]
    email: Union[EmailStr, None]
    phone_number: Union[str, None]


class RequisitesBankSchema(BaseModel):
    id: int
    fid: str
    status: str
    name: str
    bic: str
    swift: Union[str, None]
    ras_schet: str
    kor_schet: str
    currency_type: str
    address_bank: str


class RequisitesSchema(BaseModel):
    user: Union[None, RequisitesUserSchema]
    firm: Union[None, RequisitesFirmSchema]
    bank: Union[None, RequisitesBankSchema]
