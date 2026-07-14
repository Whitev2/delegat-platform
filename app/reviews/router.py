from fastapi import APIRouter, Depends

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.reviews.crud import ReviewCrud
from app.reviews.schemas import ReviewUserSchema, ReviewFirmSchema, GradeResponseSchema

router = APIRouter(
    tags=["Reviews API"]
)


@router.post("/review/user")
async def review_user(review_data: ReviewUserSchema, user: ValidateUserSchema = Depends(user_data)):
    """

    Оценка пользователя после выполненного ордера
    """
    return await ReviewCrud.review_user(data=review_data, from_user_id=user.user_id)


@router.post("/review/firm")
async def review_firm(review_data: ReviewFirmSchema, user: ValidateUserSchema = Depends(user_data)):
    """

    Оценка фирмы после выполненного ордера
    """
    return await ReviewCrud.review_firm(data=review_data, from_user_id=user.user_id)


@router.get("/review/info/user/{user_id}", response_model=GradeResponseSchema)
async def review_user_info(user_id: str):
    return await ReviewCrud.review_user_info(user_id=user_id)


@router.get("/review/info/firm/{firm_id}", response_model=GradeResponseSchema)
async def review_user_info(firm_id: str):
    return await ReviewCrud.review_firm_info(firm_id=firm_id)

