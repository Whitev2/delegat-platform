from fastapi import HTTPException

from app.auth.current_user import user_data
from app.auth.schemas import SocketAuthSchema


async def authenticate(sid, token):
    if token is None:
        return False
    print(token)

    try:

        scope = ''

        current_user = await user_data(scope)
    except HTTPException:
        return False

    if current_user is None:
        return False

    print(f"User authenticated through socket: {current_user.user_id}")
    return SocketAuthSchema(sid=sid, current_user=current_user, access_token=scope)
