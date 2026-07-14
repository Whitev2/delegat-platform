from datetime import datetime
from typing import Union

from pydantic import BaseModel, EmailStr


class BaseFirmMessageSchema(BaseModel):
    message: str


class CreateFirmSchema(BaseModel):
    inn: str
    status: Union[str, None]
    kpp: Union[str, None]
    ogrn: Union[str, None]
    org_type: Union[str, None]
    long_name: Union[str, None]
    eng_name: Union[str, None]
    director_name: Union[str, None]
    eng_director_name: Union[str, None]
    director_post: Union[str, None]
    address_fact: Union[str, None]
    address_jur: Union[str, None]
    eng_address_jur: Union[str, None]
    address_same: Union[bool, None]
    is_ip: Union[bool, None]
    email: Union[EmailStr, None]
    phone_number: Union[str, None]


class UpdateFirmSchema(BaseModel):
    inn: Union[str, None]
    status: Union[str, None]
    kpp: Union[str, None]
    ogrn: Union[str, None]
    org_type: Union[str, None]
    long_name: Union[str, None]
    eng_name: Union[str, None]
    director_name: Union[str, None]
    eng_director_name: Union[str, None]
    director_post: Union[str, None]
    address_fact: Union[str, None]
    address_jur: Union[str, None]
    eng_address_jur: Union[str, None]
    is_ip: Union[bool, None]
    email: Union[EmailStr, None]
    phone_number: Union[str, None]


class FirmResponseSchema(BaseModel):
    uid: Union[str, None]
    fid: Union[str, None]
    inn: Union[str, None]
    status: Union[str, None]
    kpp: Union[str, None]
    ogrn: Union[str, None]
    org_type: Union[str, None]
    long_name: Union[str, None]
    eng_name: Union[str, None]
    director_name: Union[str, None]
    eng_director_name: Union[str, None]
    director_post: Union[str, None]
    address_fact: Union[str, None]
    address_jur: Union[str, None]
    eng_address_jur: Union[str, None]
    is_ip: Union[bool, None]
    email: Union[EmailStr, None]
    phone_number: Union[str, None]
    created_at: datetime
    updated_at: datetime
