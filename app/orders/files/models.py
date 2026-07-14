from typing import List

from sqlalchemy import Column, String, Integer, TIMESTAMP, text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
import enum
from app.database.postgres import Base


class FileRole(enum.Enum):
    CUSTOMER = 'customer'
    PROVIDER = 'provider'
    TEMPLATE = 'template'


class InvoiceType(enum.Enum):
    BILL = "bill"
    CHECK = "check"


class FileType(enum.Enum):
    IMAGE = "image"

    ORDER_INVOICE = "order_invoice"
    ORDER_PACKING_LIST = "order_packing_list"
    FACTORY_CONTRACT = "factory_contract"
    FACTORY_INVOICE = "factory_invoice"

    LOGISTICS_CONTRACT = f"logistics_contract"
    LOGISTICS_TRANSPORTATION_REQUEST = f"logistics_transportation_request"
    LOGISTICS_COMPLETION_CERTIFICATE = f"logistics_completion_certificate"

    CUSTOMS_CUSTOMS_CLEARANCE = f"customs_customs_clearance"
    CUSTOMS_ADDITIONAL_AGREEMENT = f"customs_additional_agreement"
    CUSTOMS_COMPLETION_CERTIFICATE = f"customs_completion_certificate"

    INVOICE = f"invoice"


class Images(Base):
    __tablename__ = "order_images"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("order_documents.order_id"))

    number = Column(Integer)
    image_path = Column(String)


class Invoice(Base):
    __tablename__ = "order_invoices"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("order_documents.order_id"))

    note = Column(String, default=None)
    invoice_name = Column(String)
    invoice_path = Column(String)
    check_path = Column(String, default=None)
    is_payed = Column(Boolean, default=False)


class OrderDocument(Base):
    __tablename__ = "order_documents"

    order_id = Column(Integer, primary_key=True, unique=True, autoincrement=True)

    order_invoice = Column(String, default=None)
    order_packing_list = Column(String, default=None)

    factory_contract = Column(String, default=None)
    factory_invoice = Column(String, default=None)

    """ PROVIDER """
    logistics_contract_provider = Column(String, default=None)
    logistics_transportation_request_provider = Column(String, default=None)
    logistics_completion_certificate_provider = Column(String, default=None)

    customs_customs_clearance_provider = Column(String, default=None)
    customs_additional_agreement_provider = Column(String, default=None)
    customs_completion_certificate_provider = Column(String, default=None)

    """ CUSTOMER """
    logistics_contract_customer = Column(String, default=None)
    logistics_transportation_request_customer = Column(String, default=None)
    logistics_completion_certificate_customer = Column(String, default=None)

    customs_customs_clearance_customer = Column(String, default=None)
    customs_additional_agreement_customer = Column(String, default=None)
    customs_completion_certificate_customer = Column(String, default=None)

    """ TEMPLATES """
    logistics_contract_template = Column(String, default=None)
    logistics_transportation_request_template = Column(String, default=None)
    logistics_completion_certificate_template = Column(String, default=None)

    customs_customs_clearance_template = Column(String, default=None)
    customs_additional_agreement_template = Column(String, default=None)
    customs_completion_certificate_template = Column(String, default=None)

    invoice_template = Column(String, default=None)

    images: List[Images] = relationship(
        "Images",
        cascade="all, delete-orphan", lazy='joined'
    )  # Изображения товара

    invoices: List[Invoice] = relationship(
        "Invoice",
        cascade="all, delete-orphan", lazy='joined'
    )  # счета на оплату

    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
