from backend.app.schemas.customer_schema import CustomerCreate, CustomerUpdate
from backend.app.services import customer_service


def test_customer_create_update_and_retrieve(isolated_database):
    created = customer_service.create_customer(
        CustomerCreate(name="  Demo Contact  ", preferences=[" Email updates "])
    )
    assert created["name"] == "Demo Contact"
    assert created["preferences"] == ["Email updates"]

    updated = customer_service.update_customer(
        created["customer_id"], CustomerUpdate(company="Fictional Co")
    )
    assert updated["company"] == "Fictional Co"
    assert customer_service.get_customer(created["customer_id"])["name"] == "Demo Contact"
