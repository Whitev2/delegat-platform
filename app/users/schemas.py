from datetime import datetime
from typing import Union

from pydantic import BaseModel


class BaseUserMessageSchema(BaseModel):
    message: str


class UpdateUserSchema(BaseModel):
    full_name: Union[str, None]
    email: Union[str, None]
    phone_number: Union[str, None]
    password: Union[str, None]


class UserResponseSchema(BaseModel):
    uid: str
    full_name: str
    phone_number: str
    email: str
    site_role: str
    email_verified_at: bool
    phone_verified_at: bool
    verified_at: bool
    created_at: datetime
    updated_at: datetime
