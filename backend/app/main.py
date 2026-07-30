from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.exceptions import unhandled_exception_handler
from app.core.logging import get_logger
from app.api.router import router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)
    key_count = len(settings.groq_api_keys)
    if key_count == 0:
        logger.warning("No Groq API keys configured — pipeline calls will fail.")
    elif key_count == 1:
        logger.info("Groq API: 1 key loaded (no rotation).")
    else:
        logger.info("Groq API: %d keys loaded — automatic rotation enabled.", key_count)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.include_router(router)
    return app


app = create_app()
