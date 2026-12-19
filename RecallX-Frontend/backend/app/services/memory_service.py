import re
import sqlite3

from backend.app.database.db import connect
from backend.app.schemas.customer_schema import MemoryCreate


class MemoryAlreadyExistsError(ValueError):
    """Raised when a duplicate customer memory is submitted."""


def list_memories(customer_id: str, query: str | None = None) -> list[dict]:
    with connect() as connection:
        if query and query.strip():
            rows = connection.execute(
                """
                SELECT * FROM memories
                WHERE customer_id = ?
                  AND (instr(lower(title), lower(?)) > 0
                       OR instr(lower(content), lower(?)) > 0)
                ORDER BY memory_id DESC
                """,
                (customer_id, query.strip(), query.strip()),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT * FROM memories WHERE customer_id = ? ORDER BY memory_id DESC",
                (customer_id,),
            ).fetchall()
    return [dict(row) for row in rows]


def search_memories(query: str, customer_id: str | None = None) -> list[dict]:
    sql = """
        SELECT memories.*, customers.name AS customer_name
        FROM memories JOIN customers USING(customer_id)
        WHERE (instr(lower(memories.title), lower(?)) > 0
               OR instr(lower(memories.content), lower(?)) > 0)
    """
    parameters: list = [query.strip(), query.strip()]
    if customer_id:
        sql += " AND memories.customer_id = ?"
        parameters.append(customer_id)
    sql += " ORDER BY memory_id DESC"
    with connect() as connection:
        rows = connection.execute(sql, parameters).fetchall()
    return [dict(row) for row in rows]


def create_memory(payload: MemoryCreate) -> dict | None:
    with connect() as connection:
        if not connection.execute(
            "SELECT 1 FROM customers WHERE customer_id = ?",
            (payload.customer_id,),
        ).fetchone():
            return None
        try:
            cursor = connection.execute(
                """
                INSERT INTO memories (customer_id, category, title, content)
                VALUES (?, ?, ?, ?)
                """,
                (
                    payload.customer_id,
                    payload.category,
                    payload.title,
                    payload.content,
                ),
            )
        except sqlite3.IntegrityError as exc:
            raise MemoryAlreadyExistsError from exc
        row = connection.execute(
            "SELECT * FROM memories WHERE memory_id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)


def delete_memory(memory_id: int) -> bool:
    with connect() as connection:
        cursor = connection.execute(
            "DELETE FROM memories WHERE memory_id = ?", (memory_id,)
        )
    return cursor.rowcount > 0


def relevant_memories(customer_id: str, message: str, limit: int = 3) -> list[dict]:
    tokens = {
        token for token in re.findall(r"[a-z0-9]+", message.lower()) if len(token) > 2
    }
    if not tokens:
        return []
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM memories WHERE customer_id = ? ORDER BY memory_id DESC LIMIT 50",
            (customer_id,),
        ).fetchall()
    ranked = []
    for row in rows:
        record = dict(row)
        searchable = f'{record["category"]} {record["title"]} {record["content"]}'.lower()
        score = sum(token in searchable for token in tokens)
        if score:
            ranked.append((score, record))
    ranked.sort(key=lambda result: result[0], reverse=True)
    return [record for _, record in ranked[:limit]]
