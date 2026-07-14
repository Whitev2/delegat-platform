from typing import Union
from datetime import date
from pydantic import BaseModel


class TargetModel(BaseModel):
    user_id: Union[str, None]

    phone_number: Union[str, None]
    email: Union[str, None]

    ip_address: Union[str, None]
    country: Union[str, None]
    region: Union[str, None]

    last_visit: Union[date, None]
    first_visit: Union[date, None]