
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.health import health
from app.sockets.server import sio_app
from app.utils.event_handlers import start_app_handler, stop_app_handler
from app.auth import router as auth_router
from app.users import router as user_router
from app.orders import router as order_router
from app.orders.files import router as order_files_router
from app.offers import router as offer_router
from app.firms import router as firm_router
from app.banks import router as bank_router
from app.chats import router as chat_router
from app.targets import newsletter_router, analytics_router
from app.chats.chat_messages import router as chat_message_router
from app.reviews import router as review_router
from app.centrifugo import router as centrifugo_router



def get_app() -> FastAPI:
    fast_app = FastAPI(title="Delegat", version="0.0.1", debug=True)

    fast_app.add_event_handler("startup", start_app_handler(fast_app))
    fast_app.add_event_handler("shutdown", stop_app_handler(fast_app))

    fast_app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["content-disposition"]

    )

    fast_app.include_router(health)
    fast_app.include_router(auth_router.router)
    fast_app.include_router(user_router.router)
    fast_app.include_router(firm_router.router)
    fast_app.include_router(bank_router.router)
    fast_app.include_router(order_router.router)
    fast_app.include_router(order_files_router.router)
    fast_app.include_router(offer_router.router)
    fast_app.include_router(chat_router.router)
    fast_app.include_router(chat_message_router.router)
    fast_app.include_router(newsletter_router.router)
    fast_app.include_router(analytics_router.router)
    fast_app.include_router(review_router.router)
    fast_app.include_router(centrifugo_router.router)

    fast_app.mount("/", app=sio_app)  # sockets

    return fast_app


app = get_app()
