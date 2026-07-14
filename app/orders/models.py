import enum

from sqlalchemy import Column, String, ForeignKey, Integer, ARRAY, TIMESTAMP, text, DATE, Boolean, Enum, BIGINT
from sqlalchemy.orm import relationship
from typing import List, Dict, Optional

from sqlalchemy.orm.collections import attribute_mapped_collection

from app.chats.models import Chat
from app.database.postgres import Base
from app.offers.models import Offer


class OrderType(enum.Enum):
    DELIVERY = "delivery"
    SEARCH = "search"
    COST = "cost"


class DeliveryType(enum.Enum):
    SEA_TRANSPORT = "slow"
    GROUND_TRANSPORT = "medium"
    AIR_TRANSPORT = "fast"
    ANY = "any"


class OrderStatus(enum.Enum):
    UNPUBLISHED = "unpublished"
    PUBLISHED = "published"
    COMPLETED = "completed"
    IN_PROGRESS = "in_progress"
    PAYED = "payed"


class AdditionalServiceType(enum.Enum):
    LOGISTICS = "logistics"
    CUSTOMS_CLEARANCE = "customs_clearance"
    CERTIFICATION = "certification"
    PRODUCT_CHECK = "product_check"
    PAYMENT_FROM_THE_CONTRACTOR = "payment_from_the_contractor"
    INSURANCE = "insurance"
    OTHER = "other"


class Order(Base):
    __tablename__ = "orders"

    # сервисные данные
    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    rand_id = Column(BIGINT)
    user_id = Column(String, nullable=False)
    provider_id = Column(String, default=None)

    firm_id = Column(String, default=None)

    type: Optional[OrderType] = Column(String, nullable=False)
    status: Optional[OrderStatus] = Column(String, default='UNPUBLISHED')

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    # Адреса
    from_country = Column(String, default=None)
    from_city = Column(String, default=None)
    from_address = Column(String, default=None)
    to_country = Column(String, default=None)
    to_city = Column(String, default=None)
    to_address = Column(String, default=None)

    # контакты фабрики

    agent_fullname = Column(String, default=None)
    agent_phone_number = Column(String, default=None)
    agent_email = Column(String, default=None)

    # Товар

    name = Column(String, default=None)
    amount = Column(Integer, default=None)
    cargo_volume = Column(String, default=None)
    one_volume = Column(String, default=None)
    color = Column(String, default=None)
    gross = Column(String, default=None)
    net = Column(String, default=None)
    material = Column(String, default=None)
    sample_for_replication = Column(Boolean, default=None)
    package = Column(Boolean, default=None)
    is_logo = Column(Boolean, default=None)
    is_brand = Column(Boolean, default=None)
    brand_name = Column(String, default=None)
    location_logo = Column(String, default=None)
    description = Column(String, default=None)
    date_of_cargo_readiness = Column(DATE, default=None)
    note = Column(String, default=None)

    # Дополнительные услуги

    additional_services = Column(ARRAY(String))
    comment_for_service = Column(String, default=None)
    delivery_type: Optional[DeliveryType] = Column(String, default=None)

    offers: List[Offer] = relationship(
        "Offer",
        cascade="all, delete-orphan", lazy='joined'
    )

    chats: Dict[int, Chat] = relationship(
        "Chat",
        collection_class=attribute_mapped_collection("offer_id"),
        cascade="all, delete-orphan", lazy='joined'
    )
