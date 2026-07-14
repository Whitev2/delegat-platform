import logging

from fastapi import HTTPException

from app.auth.current_user import user_data
from app.auth.schemas import SocketAuthSchema

logger = logging.getLogger(__name__)


async def authenticate(sid, token):
    if token is None:
        return False
    logger.debug("Authenticating socket connection for sid %s", sid)

    try:

        scope = ''

        current_user = await user_data(scope)
    except HTTPException:
        return False

    if current_user is None:
        return False

    logger.info("User authenticated through socket: %s", current_user.user_id)
    return SocketAuthSchema(sid=sid, current_user=current_user, access_token=scope)
