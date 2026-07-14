from sqlalchemy import exc, delete

from app.database.postgres import Postgres
from app.targets.models import Newsletter, Target
from app.targets.schemas import TargetModel


class TargetCrudClass:

    async def subscribe_to_newsletter(self, email: str, user_id: str = 'anonim'):
        async with Postgres().get_session() as session:
            newsletter = Newsletter(user_id=user_id, email=email)
            try:
                session.add(newsletter)
                await session.commit()
            except exc.IntegrityError:
                pass

    async def unsubscribe_from_newsletter(self, email: str):
        async with Postgres().get_session() as session:
            query = delete(Newsletter).where(Newsletter.email == email)
            try:
                await session.execute(query)
                await session.commit()
            except exc.IntegrityError:
                pass

    async def set_alcs(self, data: TargetModel):
        async with Postgres().get_session() as session:
            target = Target(**data.dict(exclude_unset=True, exclude_none=True, exclude_defaults=True))

            try:
                session.add(target)
                await session.commit()
            except exc.IntegrityError:
                pass

TargetCrud = TargetCrudClass()