from fastapi import APIRouter

from app.targets.crud import TargetCrud
from app.targets.schemas import TargetModel

router = APIRouter(
    tags=["Target API"]
)


@router.post('/target')
async def subscribe_to_newsletter(data: TargetModel):
    """Сбор метрик пользователей"""
    await TargetCrud.set_alcs(data)
    return "OK"
