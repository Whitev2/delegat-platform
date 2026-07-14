from typing import List

from fastapi import APIRouter, HTTPException, status

health = APIRouter(
    tags=["health"]
)


@health.get('/')
async def ping():
    return {'ping': 'pong'}
