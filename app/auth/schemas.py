from app.banks.schemas import CreateBankSchema
from app.firms.schemas import CreateFirmSchema
from typing import Union, Any

from pydantic import BaseModel, EmailStr


class BaseAuthMessageSchema(BaseModel):
    message: str


class CreateUserSchema(BaseModel):
    email: EmailStr
    phone_number: Union[str, None]
    full_name: str
    password: str

    firm: Union[CreateFirmSchema, None] = None
    bank: Union[CreateBankSchema, None] = None


class LoginSchema(BaseModel):
    login: Union[EmailStr, str]
    password: str


class TokenSchema(BaseModel):
    refresh_token: str
    access_token: str
    access_time: int
    token_type: str = 'Bearer'
    site_role: str


class ResetPasswordSchema(BaseModel):
    token: str
    new_password: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class ValidateUserSchema(BaseModel):
    user_id: str
    site_role: str


class SocketAuthSchema(BaseModel):
    sid: Any
    current_user: ValidateUserSchema
    access_token: str
