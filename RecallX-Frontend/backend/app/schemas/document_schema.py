from pydantic import BaseModel


class DocumentSummary(BaseModel):
    document_id: int
    customer_id: str | None = None
    filename: str
    content_type: str
    size_bytes: int
    created_at: str
    excerpt: str | None = None


class DocumentDetail(DocumentSummary):
    extracted_text: str


class DocumentUploadResult(DocumentDetail):
    duplicate: bool
