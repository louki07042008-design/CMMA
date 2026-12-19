import json
import sqlite3
import uuid
from datetime import datetime, timezone

from backend.app.database.db import connect
from backend.app.schemas.customer_schema import CustomerCreate, CustomerUpdate


def _serialize_customer(row: sqlite3.Row) -> dict:
    customer = dict(row)
    try:
        customer["preferences"] = json.loads(customer.get("preferences") or "[]")
    except (TypeError, json.JSONDecodeError):
        customer["preferences"] = []
    return customer


def list_customers() -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM customers ORDER BY name COLLATE NOCASE"
        ).fetchall()
    return [_serialize_customer(row) for row in rows]


def get_customer(customer_id: str) -> dict | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()
    return _serialize_customer(row) if row else None


def create_customer(payload: CustomerCreate) -> dict:
    customer_id = f"RX-{uuid.uuid4().hex[:8].upper()}"
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO customers
                (customer_id, name, email, company, role, status, plan, preferences)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                payload.name.strip(),
                payload.email.strip(),
                payload.company.strip(),
                payload.role.strip(),
                payload.status.strip(),
                payload.plan.strip(),
                json.dumps([item.strip() for item in payload.preferences if item.strip()]),
            ),
        )
        row = connection.execute(
            "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()
    return _serialize_customer(row)


def update_customer(customer_id: str, payload: CustomerUpdate) -> dict | None:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return None
    if "preferences" in updates and updates["preferences"] is not None:
        updates["preferences"] = json.dumps(
            [item.strip() for item in updates["preferences"] if item.strip()]
        )
    for field in ("name", "email", "company", "role", "status", "plan"):
        if field in updates and updates[field] is not None:
            updates[field] = updates[field].strip()
    updates["updated_at"] = datetime.now(timezone.utc).isoformat()
    assignments = ", ".join(f"{field} = ?" for field in updates)
    values = list(updates.values()) + [customer_id]
    with connect() as connection:
        exists = connection.execute(
            "SELECT 1 FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()
        if not exists:
            return None
        connection.execute(
            f"UPDATE customers SET {assignments} WHERE customer_id = ?", values
        )
        row = connection.execute(
            "SELECT * FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone()
    return _serialize_customer(row)
