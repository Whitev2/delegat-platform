import pytest
from fastapi import FastAPI
from starlette.testclient import TestClient

from app.health import health


@pytest.fixture()
def health_app() -> FastAPI:
    """A minimal FastAPI app exposing only the real health router.

    This keeps the test suite fast and free of external services (no
    database, redis, S3 or Centrifugo) while still exercising real
    application code through the TestClient.
    """
    app = FastAPI()
    app.include_router(health)
    return app


@pytest.fixture()
def test_client(health_app: FastAPI) -> TestClient:
    with TestClient(health_app) as client:
        yield client
