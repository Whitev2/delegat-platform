from typing import List

from fastapi import APIRouter
from fastapi import Depends, HTTPException, status

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.banks.crud import BankCrud
from app.banks.exceptions import BadCreateData, AccessDenied, BankNotFound
from app.banks.schemas import BaseBankMessageSchema, BankResponseSchema, CreateBankSchema, UpdateBankSchema
from app.firms.exceptions import FirmNotFound

router = APIRouter(
    tags=["Banks API"]
)


@router.post("/firm/{firm_id}/bank/create", status_code=201, responses={201: {"model": BankResponseSchema,
                                                                              "description": "Success"},
                                                                        404: {"model": BaseBankMessageSchema,
                                                                              "description": "Firm Not found"},
                                                                        403: {"model": BaseBankMessageSchema,
                                                                              "description": "Access Denied"},
                                                                        400: {"model": BaseBankMessageSchema,
                                                                              "description": "Invalid arguments"}
                                                                        })
async def create_bank(firm_id: str, create_data: CreateBankSchema, user: ValidateUserSchema = Depends(user_data)):
    """С помощью dadata - создает банк на основе bic и ras_schet"""
    try:
        return await BankCrud.create(user_id=user.user_id, firm_id=firm_id, data=create_data)
    except BadCreateData as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_400_BAD_REQUEST)
    except FirmNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_403_FORBIDDEN)


@router.put("/bank/{bank_id}/update", responses={200: {"model": BankResponseSchema,
                                                       "description": "Success"},
                                                 404: {"model": BaseBankMessageSchema,
                                                       "description": "Firm Not found"},
                                                 403: {"model": BaseBankMessageSchema,
                                                       "description": "Access Denied"}
                                                 })
async def update_bank(bank_id: int, update_data: UpdateBankSchema, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await BankCrud.update(bank_id=bank_id, user_id=user.user_id, data=update_data)
    except FirmNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_403_FORBIDDEN)


@router.delete("/bank/{bank_id}/delete", responses={201: {"model": BankResponseSchema,
                                                          "description": "Success"},
                                                    404: {"model": BaseBankMessageSchema,
                                                          "description": "Bank Not found"},
                                                    403: {"model": BaseBankMessageSchema,
                                                          "description": "Access Denied"}
                                                    })
async def delete_bank(bank_id: int, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await BankCrud.delete(bank_id=bank_id, user_id=user.user_id)
    except BankNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_403_FORBIDDEN)


@router.get('/firm/{firm_id}/banks', responses={200: {"model": List[BankResponseSchema],
                                                      "description": "Success"}
                                                })
async def get_firm_banks(firm_id: str):
    return await BankCrud.get_firm_bank(firm_id=firm_id)
