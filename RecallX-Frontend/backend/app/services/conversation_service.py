import uuid

from backend.app.database.db import connect


def list_conversations(customer_id: str) -> dict:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT conversation_id, exchange_id, customer_id, role, message, summary, created_at
            FROM conversations WHERE customer_id = ?
            ORDER BY conversation_id
            """,
            (customer_id,),
        ).fetchall()
    messages = [dict(row) for row in rows]
    summaries = list(
        dict.fromkeys(row["summary"] for row in messages if row["summary"])
    )
    return {
        "customer_id": customer_id,
        "messages": messages,
        "summary": " ".join(summaries[-5:]),
        "conversation_count": len({row["exchange_id"] for row in messages}),
    }


def recent_messages(customer_id: str, limit: int = 8) -> list[dict]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT role, message FROM conversations
            WHERE customer_id = ?
            ORDER BY conversation_id DESC LIMIT ?
            """,
            (customer_id, limit),
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def save_exchange(
    customer_id: str, user_message: str, assistant_message: str, provider: str
) -> tuple[str, dict]:
    exchange_id = uuid.uuid4().hex
    summary = user_message[:250]
    stored_assistant = f"Grok: {assistant_message}" if provider == "grok" else assistant_message
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO conversations (exchange_id, customer_id, role, message, summary)
            VALUES (?, ?, 'user', ?, ?)
            """,
            (exchange_id, customer_id, user_message, summary),
        )
        cursor = connection.execute(
            """
            INSERT INTO conversations (exchange_id, customer_id, role, message, summary)
            VALUES (?, ?, 'assistant', ?, ?)
            """,
            (exchange_id, customer_id, stored_assistant, summary),
        )
        row = connection.execute(
            "SELECT * FROM conversations WHERE conversation_id = ?",
            (cursor.lastrowid,),
        ).fetchone()
    return exchange_id, dict(row)


def clear_conversations(customer_id: str) -> None:
    with connect() as connection:
        connection.execute(
            "DELETE FROM conversations WHERE customer_id = ?", (customer_id,)
        )
