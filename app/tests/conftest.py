import pytest
from fastapi import FastAPI
from starlette.testclient import TestClient

from app.health import health


@pytest.fixture()
def health_app() -> FastAPI:
    # only health router, никаких внешних сервисов
    app = FastAPI()
    app.include_router(health)
    return app


@pytest.fixture()
def test_client(health_app: FastAPI) -> TestClient:
    with TestClient(health_app) as client:
        yield client
