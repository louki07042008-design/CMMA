from fastapi import APIRouter, HTTPException, status

from backend.app.schemas.customer_schema import (
    CustomerCreate,
    CustomerRecord,
    CustomerUpdate,
)
from backend.app.services import customer_service


router = APIRouter(tags=["customers"])


@router.get("/customers", response_model=list[CustomerRecord])
def list_customers() -> list[dict]:
    return customer_service.list_customers()


@router.post(
    "/customers",
    response_model=CustomerRecord,
    status_code=status.HTTP_201_CREATED,
)
def create_customer(payload: CustomerCreate) -> dict:
    return customer_service.create_customer(payload)


@router.get("/customers/{customer_id}", response_model=CustomerRecord)
def get_customer(customer_id: str) -> dict:
    customer = customer_service.get_customer(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return customer


@router.put("/customers/{customer_id}", response_model=CustomerRecord)
def update_customer(customer_id: str, payload: CustomerUpdate) -> dict:
    if not payload.model_dump(exclude_unset=True):
        raise HTTPException(status_code=400, detail="Provide at least one field to update.")
    customer = customer_service.update_customer(customer_id, payload)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return customer
