from fastapi import APIRouter

health = APIRouter(
    tags=["health"]
)


@health.get('/')
async def ping() -> dict:
    return {'ping': 'pong'}


@health.get('/health')
async def healthcheck() -> dict:
    return {'status': 'ok'}
