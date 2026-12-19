import logging
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

from backend.app import config
from backend.app.database import db
from backend.app.routes import (
    analytics,
    chat,
    conversations,
    customers,
    documents,
    memories,
)
from backend.app.services import document_service


LOGGER = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.initialize_database()
    db.seed_sample_data()
    document_service.import_sample_documents()
    yield


app = FastAPI(
    title="RecallX Local API",
    description=(
        "Local REST API for customer records, document memory, analytics, "
        "and optional xAI Grok chat."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

for route_group in (
    analytics.router,
    customers.router,
    documents.router,
    memories.router,
    conversations.router,
    chat.router,
):
    app.include_router(route_group)


@app.exception_handler(sqlite3.Error)
async def sqlite_error_handler(_, exc: sqlite3.Error) -> JSONResponse:
    LOGGER.exception("A local database operation failed.", exc_info=exc)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "The local demo database is temporarily unavailable."},
    )


@app.get("/")
def root() -> dict:
    return {
        "name": "RecallX",
        "status": "ready",
        "api_docs": "/docs",
        "grok_model": config.GROK_MODEL,
    }
