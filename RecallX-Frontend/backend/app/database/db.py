import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from backend.app import config
from backend.app.database.models import SCHEMA_SQL

DEFAULT_DATABASE = config.DATABASE_PATH


def database_path() -> Path:
    path = Path(config.DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path(), timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 10000")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database() -> None:
    with connect() as connection:
        connection.executescript(SCHEMA_SQL)


def seed_sample_data() -> None:
    from data.sample_data import CUSTOMERS, MEMORIES

    with connect() as connection:
        for customer_id, customer in CUSTOMERS.items():
            connection.execute(
                """
                INSERT OR IGNORE INTO customers
                    (customer_id, name, email, company, role, status, plan, preferences)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    customer_id,
                    customer["name"],
                    customer["email"],
                    customer["company"],
                    customer["role"],
                    customer["status"],
                    customer["plan"],
                    json.dumps(customer.get("tags", [])),
                ),
            )

            for index, touchpoint in enumerate(customer["conversations"], start=1):
                exchange_id = f"sample-{customer_id}-{index}"
                summary = touchpoint["summary"]
                connection.execute(
                    """
                    INSERT OR IGNORE INTO conversations
                        (exchange_id, customer_id, role, message, summary)
                    VALUES (?, ?, 'user', ?, ?)
                    """,
                    (
                        exchange_id,
                        customer_id,
                        f'{touchpoint["title"]}: {summary}',
                        summary,
                    ),
                )
                connection.execute(
                    """
                    INSERT OR IGNORE INTO conversations
                        (exchange_id, customer_id, role, message, summary)
                    VALUES (?, ?, 'assistant', ?, ?)
                    """,
                    (
                        exchange_id,
                        customer_id,
                        "Sample interaction recorded. This is not a live assistant response.",
                        summary,
                    ),
                )
                if "attention" in touchpoint["sentiment"].lower():
                    connection.execute(
                        """
                        INSERT OR IGNORE INTO support_tickets
                            (customer_id, topic, description, status)
                        VALUES (?, ?, ?, 'open')
                        """,
                        (customer_id, touchpoint["topic"], summary),
                    )

                rating = 5 if touchpoint["sentiment"] == "Positive" else 3
                connection.execute(
                    """
                    INSERT OR IGNORE INTO feedback (customer_id, rating, sentiment, comment)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        customer_id,
                        rating,
                        touchpoint["sentiment"],
                        f'{touchpoint["title"]}: {summary}',
                    ),
                )

        for memory in MEMORIES:
            customer_id = next(
                (
                    key for key, customer in CUSTOMERS.items()
                    if customer["name"] == memory["customer"]
                ),
                None,
            )
            if customer_id:
                connection.execute(
                    """
                    INSERT OR IGNORE INTO memories (customer_id, category, title, content)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        customer_id,
                        memory["category"],
                        memory["title"],
                        memory["description"],
                    ),
                )


def reset_demo_database() -> list[str]:
    with connect() as connection:
        stored_names = [
            row["stored_name"]
            for row in connection.execute("SELECT stored_name FROM documents")
        ]
        connection.execute("DELETE FROM feedback")
        connection.execute("DELETE FROM support_tickets")
        connection.execute("DELETE FROM conversations")
        connection.execute("DELETE FROM memories")
        connection.execute("DELETE FROM documents")
        connection.execute("DELETE FROM customers")
        connection.execute("DELETE FROM sqlite_sequence WHERE name IN ('documents', 'memories', 'conversations', 'support_tickets', 'feedback')")
    seed_sample_data()
    return stored_names


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None

