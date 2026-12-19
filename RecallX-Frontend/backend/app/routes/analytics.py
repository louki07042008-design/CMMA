from fastapi import APIRouter, HTTPException, status

from backend.app import config
from backend.app.database import db
from backend.app.schemas.customer_schema import FeedbackCreate, ResetRequest
from backend.app.services import analytics_service, document_service


router = APIRouter(tags=["analytics"])


@router.get("/analytics/overview")
def analytics_overview() -> dict:
    return analytics_service.overview()


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
def create_feedback(payload: FeedbackCreate) -> dict:
    feedback = analytics_service.record_feedback(
        payload.customer_id, payload.rating, payload.sentiment, payload.comment
    )
    if feedback is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return feedback


@router.post("/admin/reset-demo-data")
def reset_demo_data(payload: ResetRequest) -> dict:
    if not payload.confirm:
        raise HTTPException(
            status_code=400,
            detail="Confirm the reset before clearing demo data.",
        )
    stored_names = db.reset_demo_database()
    for stored_name in stored_names:
        document_service.remove_stored_document(stored_name)
    sample_documents = document_service.import_sample_documents()
    return {
        "status": "reset",
        "message": "Demo data was restored from the fictional sample records.",
        "sample_documents": sample_documents,
    }


@router.get("/health")
def health() -> dict:
    with db.connect() as connection:
        connection.execute("SELECT 1").fetchone()
    return {
        "status": "ok",
        "database": "connected",
        "mode": "local-demo",
        "grok_configured": bool(config.XAI_API_KEY),
    }
