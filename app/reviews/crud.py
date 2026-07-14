from sqlalchemy import select

from app.database.postgres import Postgres
from app.reviews.models import ReviewUser, ReviewFirm
from app.reviews.schemas import ReviewUserSchema, ReviewFirmSchema, GradeResponseSchema


class ReviewCrudClass:

    @staticmethod
    async def review_user(data: ReviewUserSchema, from_user_id: str):
        if data.grade > 5:
            data.grade = 5
        if data.grade < 1:
            data.grade = 1

        async with Postgres().get_session() as session:

            review = ReviewUser(from_user_id=from_user_id, **data.dict())

            session.add(review)
            await session.commit()
        return "OK"

    @staticmethod
    async def review_firm(from_user_id: str, data: ReviewFirmSchema):
        if data.grade > 5:
            data.grade = 5
        if data.grade < 1:
            data.grade = 1
        review = ReviewFirm(from_user_id=from_user_id, **data.dict())

        async with Postgres().get_session() as session:
            session.add(review)
            await session.commit()
        return "OK"

    @staticmethod
    async def review_user_info(user_id: str) -> GradeResponseSchema:
        query = select(ReviewUser).where(ReviewUser.user_id == user_id)

        async with Postgres().get_session() as session:
            result = await session.execute(query)
            reviews = result.all()

        review_count = 0
        review_grade_sum = 0
        for review in reviews:
            review: ReviewUser = review[0]

            review_count += 1
            review_grade_sum += review.grade
        return GradeResponseSchema(amount_reviews=review_count, grade=review_grade_sum / review_count if review_count > 0 else 5.0)


    @staticmethod
    async def review_firm_info(firm_id: str) -> GradeResponseSchema:
        query = select(ReviewFirm).where(ReviewFirm.firm_id == firm_id)

        async with Postgres().get_session() as session:
            result = await session.execute(query)
            reviews = result.all()

        review_count = 0
        review_grade_sum = 0
        for review in reviews:
            review: ReviewFirm = review[0]

            review_count += 1
            review_grade_sum += review.grade

        return GradeResponseSchema(amount_reviews=review_count, grade=review_grade_sum / review_count if review_count > 0 else 5.0)


ReviewCrud = ReviewCrudClass()
