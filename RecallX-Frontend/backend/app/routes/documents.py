from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import Response

from backend.app.config import MAX_UPLOAD_BYTES
from backend.app.schemas.document_schema import (
    DocumentDetail,
    DocumentSummary,
    DocumentUploadResult,
)
from backend.app.services import document_service


router = APIRouter(tags=["documents"])


@router.post(
    "/documents/upload",
    response_model=DocumentUploadResult,
    status_code=status.HTTP_200_OK,
)
async def upload_document(
    file: UploadFile = File(...),
    customer_id: str | None = Form(default=None),
) -> dict:
    payload = await file.read(MAX_UPLOAD_BYTES + 1)
    try:
        document, created = document_service.store_document(
            file.filename or "",
            payload,
            customer_id.strip() if customer_id else None,
        )
    except document_service.DocumentProcessingError as exc:
        code = 413 if "5 MB" in str(exc) else 400
        raise HTTPException(status_code=code, detail=str(exc)) from exc
    document["duplicate"] = not created
    return document


@router.get("/documents/search", response_model=list[DocumentSummary])
def search_documents(
    q: str = Query(min_length=1, max_length=200),
    customer_id: str | None = None,
) -> list[dict]:
    if not q.strip():
        raise HTTPException(status_code=422, detail="Enter a search term.")
    return document_service.search_documents(q, customer_id)


@router.get("/documents", response_model=list[DocumentSummary])
def list_documents(
    customer_id: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
) -> list[dict]:
    return document_service.list_documents(customer_id, limit)


@router.get("/documents/{document_id}", response_model=DocumentDetail)
def get_document(document_id: int) -> dict:
    document = document_service.get_document(document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return document


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int) -> Response:
    if not document_service.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
