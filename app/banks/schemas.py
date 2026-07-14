from datetime import datetime
from typing import Union

from pydantic import BaseModel, EmailStr

class BaseBankMessageSchema(BaseModel):
    message: str

class CreateBankSchema(BaseModel):
    bic: str
    ras_schet: str
    status: Union[str, None]
    name: Union[str, None]
    swift: Union[str, None]
    kor_schet: Union[str, None]
    currency_type: Union[str, None]
    address_bank: Union[str, None]


class UpdateBankSchema(BaseModel):
    bic: Union[str, None]
    ras_schet: Union[str, None]
    status: Union[str, None]
    name: Union[str, None]
    swift: Union[str, None]
    kor_schet: Union[str, None]
    currency_type: Union[str, None]
    address_bank: Union[str, None]


class BankResponseSchema(BaseModel):
    id: int
    fid: str
    status: str
    name: str
    bic: str
    swift: Union[str, None]
    ras_schet: str
    kor_schet: str
    currency_type: str
    address_bank: str
