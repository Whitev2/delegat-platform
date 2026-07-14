import logging

import socketio

logger = logging.getLogger(__name__)


class BaseNamespace(socketio.AsyncNamespace):

    async def check(self, sid, msg):
        """check data"""
        if not isinstance(msg, dict):
            logger.warning('sid %s params msg is not dict', sid)
            return await self.disconnect(sid=sid)

        room = msg.get('chat_id')
        if not room:
            logger.warning('sid %s the param room is None', sid)
            return await self.disconnect(sid=sid)

        return f'{room}'

    async def on_connect(self, sid, environ, auth):
        logger.info("Socket connected: %s", sid)

    async def on_join_base_room(self, sid):
        self.enter_room(sid=sid, room="base")

    async def on_leave_base_room(self, sid):
        self.leave_room(sid=sid, room="base")

    async def on_join_room(self, sid, msg):
        room = await self.check(sid, msg=msg)
        self.enter_room(sid=sid, room=room)

    async def on_leave_room(self, sid, msg):
        room = await self.check(sid, msg=msg)
        self.leave_room(sid=sid, room=room)

    async def on_disconnect(self, sid):
        rooms = self.rooms(sid)
        for room in rooms:
            self.leave_room(sid=sid, room=room)

        logger.info("Socket disconnected: %s", sid)
