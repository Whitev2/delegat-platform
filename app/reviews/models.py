from sqlalchemy import Column, String, TIMESTAMP, text, Integer, FLOAT

from app.database.postgres import Base


class ReviewUser(Base):
    __tablename__ = "review_user"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    from_user_id = Column(String)

    user_id = Column(String)
    grade = Column(FLOAT)
    review = Column(String, default=None)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))


class ReviewFirm(Base):
    __tablename__ = "review_firm"

    id = Column(Integer, primary_key=True, unique=True, autoincrement=True)
    from_user_id = Column(String)

    firm_id = Column(String)
    grade = Column(FLOAT)
    review = Column(String, default=None)

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
