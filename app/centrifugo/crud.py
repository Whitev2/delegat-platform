import logging
from typing import Union, List

from app.config import config
from app.connectors.cent_client import AsyncCent

logger = logging.getLogger(__name__)


class Centrifugo:
    def __init__(self):
        self.cent = AsyncCent(address=config.SOCKET_URL, api_key=config.SOCKET_KEY)

    @classmethod
    async def get_channel_name(cls, chat_id: int, is_group_chat: bool):
        if is_group_chat:
            channel = f"group:{chat_id}"
        else:
            channel = f"private_chat:{chat_id}"

        return channel

    async def sub_user_to_channel(
        self, participant_ids: List[int], chat_id: int, is_group_chat: bool
    ):
        channel = await self.get_channel_name(chat_id=chat_id, is_group_chat=is_group_chat)
        logger.debug("Subscribing users to a Centrifugo channel")

        for participant_id in participant_ids:
            # await self.cent.subscribe(participant_id, channel)
            logger.debug("User <%s> successfully subscribed to channel %s", participant_id, channel)
            await self.cent.add(
                "subscribe", self.cent.get_subscribe_params(str(participant_id), channel)
            )

        await self.cent.send()

    async def publish(
            self,
            channel: str,
            data: dict,
            skip_history: bool = False,
            chat_id: Union[str, int] = None,
            is_group_chat: bool = False
    ):
        if chat_id:
            channel += f":{chat_id}"
        logger.debug("Publishing a message to Centrifugo channel %s", channel)
        return await self.cent.publish(channel=channel, data=data, skip_history=skip_history)

    async def broadcast(self, channels: List, data, skip_history: bool = False):
        return await self.cent.broadcast(channels=channels, data=data, skip_history=skip_history)


centrifugo = Centrifugo()
