from contextlib import asynccontextmanager
from typing import AsyncIterator, Callable

from fastapi import FastAPI
from loguru import logger

from app.database.postgres import Postgres


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan.

    Startup work is fully awaited *before* the app starts serving requests,
    and shutdown work runs after the app stops. Using a lifespan context
    manager (instead of ``add_event_handler``) guarantees that the Postgres
    engine is initialised before the first request is handled.
    """
    logger.info("Running app start handler.")
    await Postgres.connect_to_storage()
    try:
        yield
    finally:
        logger.info("Running app shutdown handler.")
        if Postgres.engine is not None:
            await Postgres.engine.dispose()


def start_app_handler(app: FastAPI) -> Callable:
    """Backwards-compatible startup handler.

    Prefer :func:`lifespan`; this remains for any callers still using
    ``add_event_handler`` and awaits startup work properly.
    """

    async def startup() -> None:
        logger.info("Running app start handler.")
        await Postgres.connect_to_storage()

    return startup


def stop_app_handler(app: FastAPI) -> Callable:
    async def shutdown() -> None:
        logger.info("Running app shutdown handler.")
        if Postgres.engine is not None:
            await Postgres.engine.dispose()

    return shutdown
