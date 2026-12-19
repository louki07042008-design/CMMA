import logging

from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.chat_schema import ChatRequest, ChatResponse
from backend.app.services import chat_service


LOGGER = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def send_chat_message(payload: ChatRequest) -> dict:
    if not payload.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be blank.")
    response = chat_service.send_message(payload)
    if response is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    if response["warning"]:
        LOGGER.info("Using local demo fallback for customer-scoped chat.")
    return response
