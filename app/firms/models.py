from typing import Dict

from sqlalchemy import Column, String, TIMESTAMP, BOOLEAN, text
from sqlalchemy.orm import relationship
from sqlalchemy.orm.collections import attribute_mapped_collection

from app.banks.models import Bank
from app.database.postgres import Base


class Firm(Base):
    __tablename__ = "firms"

    fid = Column(String, primary_key=True)
    uid = Column(String, nullable=False)
    is_ip = Column(BOOLEAN, default=False)

    status = Column(String)

    org_type = Column(String)

    long_name = Column(String)
    short_name = Column(String)
    eng_name = Column(String)

    inn = Column(String)
    kpp = Column(String)
    ogrn = Column(String)

    address_fact = Column(String)
    address_jur = Column(String)
    eng_address_jur = Column(String)
    address_same = Column(BOOLEAN, default=None)

    director_name = Column(String)
    director_post = Column(String)
    eng_director_name = Column(String)

    phone_number = Column(String)
    email = Column(String)

    is_active = Column(BOOLEAN, default=False)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))

    banks: Dict[str, Bank] = relationship(
        "Bank",
        collection_class=attribute_mapped_collection("currency_type"),
        cascade="all, delete-orphan", lazy='joined'
    )
