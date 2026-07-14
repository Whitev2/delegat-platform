from sqlalchemy import Column, String, Integer, DATE

from app.database.postgres import Base


class Newsletter(Base):
    __tablename__ = "newsletter"

    email = Column(String, unique=True, primary_key=True)
    user_id = Column(String, default='anonim')


class Target(Base):
    __tablename__ = "target"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)

    user_id = Column(String, default='anonim')

    phone_number = Column(String, nullable=True)
    email = Column(String, nullable=True)

    ip_address = Column(String, nullable=True)
    country = Column(String, nullable=True)
    region = Column(String, nullable=True)

    last_visit = Column(DATE)
    first_visit = Column(DATE)
