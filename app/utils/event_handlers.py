

from typing import Callable
from fastapi_cache import FastAPICache
from fastapi import FastAPI
from fastapi_cache.backends.redis import RedisBackend
from loguru import logger

from app.database.postgres import Postgres

event = FastAPI


def start_app_handler(app: FastAPI) -> Callable:
    async def startup() -> None:
        logger.info("Running app start handler.")
        postgres = Postgres()
        await postgres.connect_to_storage()
    return startup


def stop_app_handler(app: FastAPI) -> Callable:
    def shutdown() -> None:
        logger.info("Running app shutdown handler.")
    return shutdown
