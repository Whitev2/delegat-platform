from sqlalchemy import Column, String, ForeignKey, TIMESTAMP, text, Integer

from app.database.postgres import Base


class Bank(Base):
    __tablename__ = "banks"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    fid = Column(String, ForeignKey("firms.fid"))

    status = Column(String)

    name = Column(String)
    bic = Column(String)
    swift = Column(String)
    ras_schet = Column(String)
    kor_schet = Column(String)
    currency_type = Column(String)
    address_bank = Column(String)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
