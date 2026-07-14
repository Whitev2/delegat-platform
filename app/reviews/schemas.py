from typing import Union

from pydantic import BaseModel


class ReviewUserSchema(BaseModel):
    user_id: str
    grade: float
    review: Union[str, None]


class ReviewFirmSchema(BaseModel):
    firm_id: str
    grade: float
    review: Union[str, None]


class GradeResponseSchema(BaseModel):
    amount_reviews: int
    grade: float

