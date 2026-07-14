from sqlalchemy import Column, String, TIMESTAMP, BOOLEAN, text, DateTime

from app.database.postgres import Base


class Customer(Base):
    __tablename__ = "customers"

    uid = Column(String, primary_key=True, unique=True)

    email = Column(String, unique=True)
    phone_number = Column(String, unique=True)

    email_verified_at = Column(BOOLEAN, default=False)
    phone_verified_at = Column(BOOLEAN, default=False)

    site_role = Column(String, default="customer")

    full_name = Column(String, default=None)

    last_online = Column(DateTime)
    is_online = Column(BOOLEAN)

    status = Column(String, default="active")
    avatar_path = Column(String)

    verified_at = Column(BOOLEAN, default=False)

    hash_password = Column(String(2048), default=None)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))


class Provider(Base):
    __tablename__ = "providers"

    uid = Column(String, primary_key=True, unique=True)

    email = Column(String, unique=True)
    phone_number = Column(String, unique=True)

    email_verified_at = Column(BOOLEAN, default=False)
    phone_verified_at = Column(BOOLEAN, default=False)

    site_role = Column(String, default="provider")

    full_name = Column(String, default=None)

    last_online = Column(DateTime)
    is_online = Column(BOOLEAN)

    status = Column(String, default="active")
    avatar_path = Column(String)

    verified_at = Column(BOOLEAN, default=False)

    hash_password = Column(String(2048), default=None)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
