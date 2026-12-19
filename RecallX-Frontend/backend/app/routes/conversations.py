from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response

from backend.app.services import conversation_service, customer_service


router = APIRouter(tags=["conversations"])


@router.get("/customers/{customer_id}/conversations")
def list_conversations(customer_id: str) -> dict:
    if customer_service.get_customer(customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return conversation_service.list_conversations(customer_id)


@router.delete(
    "/customers/{customer_id}/conversations",
    status_code=status.HTTP_204_NO_CONTENT,
)
def clear_conversations(customer_id: str) -> Response:
    if customer_service.get_customer(customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    conversation_service.clear_conversations(customer_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
