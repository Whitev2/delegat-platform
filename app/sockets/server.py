import socketio

from app.sockets.BaseNameSpace import BaseNamespace

sio_server = socketio.AsyncServer(
    async_mode="asgi", cors_allowed_origins='*', always_connect=True
)

sio_app = socketio.ASGIApp(socketio_server=sio_server)

sio_server.register_namespace(BaseNamespace("/socket"))





