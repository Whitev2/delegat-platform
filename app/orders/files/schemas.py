import json
from typing import Union

from pydantic import BaseModel


class BaseFileMessageSchema(BaseModel):
    message: str


class BaseInvoiceSchema(BaseModel):
    note: str

    @classmethod
    def __get_validators__(cls):
        yield cls.validate_to_json

    @classmethod
    def validate_to_json(cls, value):
        if isinstance(value, str):
            return cls(**json.loads(value))
        return value


class InvoiceSchema(BaseModel):
    id: int
    note: Union[str, None]
    invoice_name: str
    invoice_path: str
    check_path: Union[str, None]
    is_payed: Union[bool, None]
