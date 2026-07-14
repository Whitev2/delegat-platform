from typing import List

from fastapi import APIRouter, HTTPException, status
from fastapi import Depends

from app.auth.current_user import user_data
from app.auth.schemas import ValidateUserSchema
from app.firms.crud import FirmCrud
from app.firms.exceptions import BadCreateData, FirmNotFound, AccessDenied
from app.firms.schemas import CreateFirmSchema, FirmResponseSchema, UpdateFirmSchema, BaseFirmMessageSchema

router = APIRouter(
    tags=["Firms API"]
)


@router.post("/firm/create", status_code=201, responses={201: {"model": FirmResponseSchema,
                                                               "description": "Success"}
                                                         })
async def create_firm(create_data: CreateFirmSchema, user: ValidateUserSchema = Depends(user_data)):
    try:
        response = await FirmCrud.create(user_id=user.user_id, data=create_data)
        return response

    except BadCreateData as e:
        raise HTTPException(detail=e, status_code=status.HTTP_400_BAD_REQUEST)


@router.delete("/firm/{firm_id}/delete", status_code=200, responses={200: {"model": FirmResponseSchema,
                                                                           "description": "Success"},
                                                                     403: {"model": BaseFirmMessageSchema,
                                                                           "description": "Access Denied"},
                                                                     404: {"model": BaseFirmMessageSchema,
                                                                           "description": "Not Found"}
                                                                     })
async def delete_firm(firm_id: str, user: ValidateUserSchema = Depends(user_data)):
    try:
        return await FirmCrud.delete(firm_id=firm_id, user_id=user.user_id)
    except FirmNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_403_FORBIDDEN)


@router.put("/firm/{firm_id}/update", status_code=200, responses={200: {"model": FirmResponseSchema,
                                                                        "description": "Success"},
                                                                  403: {"model": BaseFirmMessageSchema,
                                                                        "description": "Access Denied"},
                                                                  404: {"model": BaseFirmMessageSchema,
                                                                        "description": "Not Found"}
                                                                  })
async def update_firm(firm_id: str, update_data: UpdateFirmSchema, user: ValidateUserSchema = Depends(user_data)):
    try:
        response = await FirmCrud.update(firm_id=firm_id, user_id=user.user_id, data=update_data)
        return response

    except FirmNotFound as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_404_NOT_FOUND)
    except AccessDenied as e:
        raise HTTPException(detail=e.detail, status_code=status.HTTP_403_FORBIDDEN)


@router.get("/firms", response_model=List[FirmResponseSchema], responses={200: {"model": List[FirmResponseSchema],
                                                                                "description": "Success"}
                                                                          })
async def get_user_firms(user: ValidateUserSchema = Depends(user_data)):
    """
    Вернет список фирм пользователя
    """
    return await FirmCrud.get_user_firms(user_id=user.user_id)


@router.get("/user/{user_id}/firms", response_model=List[FirmResponseSchema], responses={
    200: {
        "model": List[FirmResponseSchema],
        "description": "Success"
    }
})
async def get_user_firms_by_id(user_id: str):
    """
    Вернет список фирм пользователя по user_id
    """

    return await FirmCrud.get_user_firms(user_id=user_id)
