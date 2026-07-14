import enum
from typing import Optional

from sqlalchemy import Column, String, ForeignKey, Integer, TIMESTAMP, text, FLOAT

from app.database.postgres import Base


class OfferStatus(enum.Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PENDING = "pending"


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)

    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)

    owner_id = Column(String, nullable=False)
    firm_id = Column(String, nullable=False)

    offer_message = Column(String)
    offer_price = Column(FLOAT)

    status: Optional[OfferStatus] = Column(String, default="PENDING")

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
