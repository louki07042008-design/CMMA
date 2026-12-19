from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import Response

from backend.app.schemas.customer_schema import MemoryCreate
from backend.app.services import customer_service, memory_service


router = APIRouter(tags=["memories"])


@router.get("/customers/{customer_id}/memories")
def list_customer_memories(
    customer_id: str,
    q: str | None = Query(default=None, max_length=200),
) -> list[dict]:
    if customer_service.get_customer(customer_id) is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return memory_service.list_memories(customer_id, q)


@router.get("/memories/search")
def search_memories(
    q: str = Query(min_length=1, max_length=200),
    customer_id: str | None = None,
) -> list[dict]:
    if not q.strip():
        raise HTTPException(status_code=422, detail="Enter a search term.")
    return memory_service.search_memories(q, customer_id)


@router.post("/memories", status_code=status.HTTP_201_CREATED)
def create_memory(payload: MemoryCreate) -> dict:
    try:
        memory = memory_service.create_memory(payload)
    except memory_service.MemoryAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail="This memory already exists.") from exc
    if memory is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return memory


@router.delete("/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_memory(memory_id: int) -> Response:
    if not memory_service.delete_memory(memory_id):
        raise HTTPException(status_code=404, detail="Memory not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
