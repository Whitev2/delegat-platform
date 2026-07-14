from fastapi import HTTPException

from fastapi import Depends
from starlette import status

from app.auth.oauth2 import JWTBearer, JwtHandler
from app.auth.schemas import ValidateUserSchema


async def user_data(token: str = Depends(JWTBearer())) -> ValidateUserSchema:

    cred_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credentials are not valid")
    if token is None:
        raise cred_error

    # token_status = await DataRedis().get_data(token)

    # if token_status == 'blocked':
    #    raise cred_error

    payload = JwtHandler().decode_access_token(token)

    if payload is None:
        raise cred_error

    if payload.get('type') != 'access':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    user_id = payload.get("sub")
    if user_id is None:
        raise cred_error

    site_role: str = payload.get("site_role")

    return ValidateUserSchema(user_id=user_id, site_role=site_role)
