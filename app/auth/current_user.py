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


# User ids are prefixed with a single character encoding the role:
#   "c" -> customer, "p" -> provider.
ROLE_PREFIX = {"customer": "c", "provider": "p"}


def require_role(role: str):
    """Build a dependency that only allows users with the given role.

    Replaces inline checks such as ``if user.user_id[0] == 'p'`` scattered
    across routers with a single reusable ``Depends``.
    """

    expected_prefix = ROLE_PREFIX[role]

    async def _require_role(user: ValidateUserSchema = Depends(user_data)) -> ValidateUserSchema:
        if not user.user_id or user.user_id[0] != expected_prefix:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This action requires a {role} account",
            )
        return user

    return _require_role


# Ready-made dependencies for the two roles.
require_customer = require_role("customer")
require_provider = require_role("provider")
