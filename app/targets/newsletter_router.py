from typing import List
from fastapi import APIRouter, Depends, HTTPException

from app.targets.crud import TargetCrud

router = APIRouter(
    tags=["NewSletter API"]
)


@router.get('/subscribe-to-newsletter/{email}')
async def subscribe_to_newsletter(email: str):
    """Подписка на рассылку новостей"""
    await TargetCrud.subscribe_to_newsletter(email=email)


@router.get('/unsubscribe-from-newsletter/{email}')
async def subscribe_from_newsletter(email: str):
    """Отписка от рассылки новостей"""
    await TargetCrud.unsubscribe_from_newsletter(email=email)
