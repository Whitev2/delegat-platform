import json
import logging

import aiohttp

logger = logging.getLogger(__name__)


def to_bytes(s):
    return s.encode("latin-1")


class AsyncCent:
    def __init__(self, address, api_key="", json_encoder=None, **kwargs):
        """
        :param address: Centrifugo address
        :param api_key: Centrifugo API key
        :param json_encoder: custom JSON encoder
        """

        self.address = address
        self.api_key = api_key
        self.json_encoder = json_encoder
        self.kwargs = kwargs
        self._messages = []

    async def _check_empty(self):
        if self._messages:
            raise Exception("client command buffer not empty, send commands or reset client")

    async def add(self, method, params):
        data = {"method": method, "params": params}
        self._messages.append(data)

    async def _send_one(self):
        data = await self.send()
        data = json.loads(data)
        error = data.get("error", None)
        if error:
            raise Exception(error)
        return data.get("result")

    async def send(self, method=None, params=None):
        if method and params is not None:
            await self.add(method, params)

        messages = self._messages[:]
        self._messages = []

        data = to_bytes("\n".join([json.dumps(x, cls=self.json_encoder) for x in messages]))
        response = await self._send(self.address, data)

        return response

    def reset(self):
        self._messages = []

    async def _send(self, url, data):
        """
        Send a request to a remote web server using HTTP POST.
        """
        headers = {"Content-type": "application/json"}
        if self.api_key:
            headers["Authorization"] = "apikey " + self.api_key
        logger.debug("Sending Centrifugo request payload: %s", data)
        async with aiohttp.request("POST", url, headers=headers, data=data) as resp:
            resp.raise_for_status()
            return await resp.text()

    @staticmethod
    def get_publish_params(channel, data, skip_history=False):
        params = {
            "channel": channel,
            "data": data,
            "skip_history": skip_history,
        }
        return params

    @staticmethod
    def get_broadcast_params(channels, data, skip_history=False):
        params = {
            "channels": channels,
            "data": data,
            "skip_history": skip_history,
        }
        return params

    @staticmethod
    def get_subscribe_params(user, channel):
        params = {"user": str(user), "channel": channel}
        return params

    @staticmethod
    def get_unsubscribe_params(user, channel):
        params = {"user": user, "channel": channel}
        return params

    @staticmethod
    def get_disconnect_params(user):
        params = {"user": user}
        return params

    @staticmethod
    def get_presence_params(channel):
        return {"channel": channel}

    @staticmethod
    def get_presence_stats_params(channel):
        return {"channel": channel}

    @staticmethod
    def get_history_params(channel, limit=0, since=None, reverse=False):
        params = {
            "channel": channel,
            "limit": limit,
            "reverse": reverse,
        }
        if since:
            params["since"] = {"offset": since["offset"], "epoch": since["epoch"]}
        return params

    @staticmethod
    def get_history_remove_params(channel):
        return {"channel": channel}

    @staticmethod
    def get_channels_params(pattern=""):
        return {"pattern": pattern}

    @staticmethod
    def get_info_params():
        return {}

    async def publish(self, channel, data, skip_history=False):
        await self._check_empty()
        await self.add("publish", self.get_publish_params(channel, data, skip_history=skip_history))
        result = await self._send_one()
        return result

    async def broadcast(self, channels, data, skip_history=False):
        await self._check_empty()
        await self.add("broadcast", self.get_broadcast_params(
            channels, data, skip_history=skip_history))
        await self._send_one()
        return

    async def subscribe(self, user, channel):
        await self._check_empty()
        await self.add("subscribe", self.get_subscribe_params(str(user), channel))
        await self._send_one()
        return

    async def unsubscribe(self, user, channel):
        await self._check_empty()
        await self.add("unsubscribe", self.get_unsubscribe_params(user, channel))
        await self._send_one()
        return

    async def disconnect(self, user):
        await self._check_empty()
        await self.add("disconnect", self.get_disconnect_params(user))
        await self._send_one()
        return

    async def presence(self, channel):
        await self._check_empty()
        await self.add("presence", self.get_presence_params(channel))
        result = await self._send_one()
        return result["presence"]

    async def presence_stats(self, channel):
        await self._check_empty()
        await self.add("presence_stats", self.get_presence_stats_params(channel))
        result = await self._send_one()
        return {
            "num_clients": result["num_clients"],
            "num_users": result["num_users"],
        }

    async def history(self, channel, limit=0, since=None, reverse=False):
        await self._check_empty()
        await self.add(
            "history", self.get_history_params(channel, limit=limit, since=since, reverse=reverse)
        )
        result = await self._send_one()
        return {
            "publications": result.get("publications", []),
            "offset": result.get("offset", 0),
            "epoch": result.get("epoch", ""),
        }

    async def history_remove(self, channel):
        await self._check_empty()
        await self.add("history_remove", self.get_history_remove_params(channel))
        await self._send_one()
        return

    async def channels(self, pattern=""):
        await self._check_empty()
        await self.add("channels", params=self.get_channels_params(pattern=pattern))
        result = await self._send_one()
        return result["channels"]

    async def info(self):
        await self._check_empty()
        await self.add("info", self.get_info_params())
        result = await self._send_one()
        return result
