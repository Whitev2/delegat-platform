import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def site_role_from_uid(user_id: str) -> Optional[str]:
    try:
        if user_id[0] == "c":
            return "customer"
        elif user_id[0] == "p":
            return "provider"
        else:
            return None
    except Exception as e:
        logger.warning("Could not derive site role from user id %r: %s", user_id, e)
        return None

