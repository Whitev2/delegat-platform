import socketio


class BaseNamespace(socketio.AsyncNamespace):

    async def check(self, sid, msg):
        """check data"""
        if not isinstance(msg, dict):
            print(f'sid {sid} params msg is not dict')
            return await self.disconnect(sid=sid)

        room = msg.get('chat_id')
        if not room:
            print(f'sid {sid} the param room is None')
            return await self.disconnect(sid=sid)

        return f'{room}'

    async def on_connect(self, sid, environ, auth):
        print("connected!!")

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

        print("disconnected!!!!!")
