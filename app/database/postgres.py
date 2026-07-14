import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, AsyncEngine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.config import config

logger = logging.getLogger(__name__)

Base = declarative_base()


class Postgres:
    """Async Postgres connection holder.

    ``engine`` and the session factory are created once at application
    startup via :meth:`connect_to_storage` and shared across the process.
    """

    engine: Optional[AsyncEngine] = None
    _session_factory: Optional[sessionmaker] = None

    @classmethod
    async def connect_to_storage(cls) -> None:
        cls.engine = create_async_engine(config.PostgresUrl, echo=False)
        cls._session_factory = sessionmaker(
            cls.engine, class_=AsyncSession, expire_on_commit=False
        )
        logger.info("Postgres engine initialised.")

    @classmethod
    def async_session_generator(cls) -> sessionmaker:
        if cls._session_factory is None:
            if cls.engine is None:
                raise RuntimeError(
                    "Postgres engine is not initialised. "
                    "Call Postgres.connect_to_storage() during startup."
                )
            cls._session_factory = sessionmaker(
                cls.engine, class_=AsyncSession, expire_on_commit=False
            )
        return cls._session_factory

    @asynccontextmanager
    async def get_session(self) -> AsyncIterator[AsyncSession]:
        """Yield an :class:`AsyncSession` that is always closed safely.

        Using ``async with session_factory()`` guarantees the session is
        released even when the caller raises, so the connection is never
        leaked back to the pool in a dirty state.
        """
        session_factory = self.async_session_generator()
        session: AsyncSession = session_factory()
        try:
            yield session
        finally:
            await session.close()
