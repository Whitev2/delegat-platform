from contextlib import asynccontextmanager
from typing import AsyncIterator, Callable

from fastapi import FastAPI
from loguru import logger

from app.database.postgres import Postgres


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # startup awaited before serving -> engine ready for first request
    logger.info("Running app start handler.")
    await Postgres.connect_to_storage()
    try:
        yield
    finally:
        logger.info("Running app shutdown handler.")
        if Postgres.engine is not None:
            await Postgres.engine.dispose()


def start_app_handler(app: FastAPI) -> Callable:
    # legacy add_event_handler path; prefer lifespan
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
