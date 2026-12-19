from backend.app.database.db import connect


def overview() -> dict:
    with connect() as connection:
        counts = {
            "customers": connection.execute(
                "SELECT COUNT(*) FROM customers"
            ).fetchone()[0],
            "documents": connection.execute(
                "SELECT COUNT(*) FROM documents"
            ).fetchone()[0],
            "conversations": connection.execute(
                "SELECT COUNT(DISTINCT exchange_id) FROM conversations"
            ).fetchone()[0],
            "memories": connection.execute(
                "SELECT COUNT(*) FROM memories"
            ).fetchone()[0],
            "support_tickets": connection.execute(
                "SELECT COUNT(*) FROM support_tickets"
            ).fetchone()[0],
        }
        frequent_topics = [
            dict(row)
            for row in connection.execute(
                """
                SELECT title AS topic, COUNT(*) AS count
                FROM memories WHERE category = 'Topic'
                GROUP BY title ORDER BY count DESC, topic LIMIT 10
                """
            )
        ]
        support_requests = [
            dict(row)
            for row in connection.execute(
                """
                SELECT topic, status, COUNT(*) AS count
                FROM support_tickets GROUP BY topic, status ORDER BY count DESC
                """
            )
        ]
        feedback = connection.execute(
            """
            SELECT COUNT(*) AS count, COALESCE(ROUND(AVG(rating), 2), 0) AS average_rating
            FROM feedback
            """
        ).fetchone()
        feedback_by_sentiment = [
            dict(row)
            for row in connection.execute(
                "SELECT sentiment, COUNT(*) AS count FROM feedback GROUP BY sentiment"
            )
        ]
        unresolved = [
            dict(row)
            for row in connection.execute(
                """
                SELECT tickets.ticket_id, tickets.customer_id,
                       customers.name AS customer, tickets.topic,
                       tickets.description, tickets.created_at
                FROM support_tickets AS tickets
                JOIN customers USING(customer_id)
                WHERE tickets.status = 'open'
                ORDER BY tickets.created_at DESC
                """
            )
        ]
        customer_interactions = [
            dict(row)
            for row in connection.execute(
                """
                SELECT customers.customer_id, customers.name,
                       COUNT(DISTINCT conversations.exchange_id) AS interactions
                FROM customers
                LEFT JOIN conversations USING(customer_id)
                GROUP BY customers.customer_id
                ORDER BY interactions DESC, customers.name
                """
            )
        ]
        recent_activity = [
            dict(row)
            for row in connection.execute(
                """
                SELECT conversations.customer_id, customers.name AS customer,
                       conversations.summary, conversations.created_at
                FROM conversations
                JOIN customers USING(customer_id)
                WHERE conversations.role = 'assistant'
                ORDER BY conversations.conversation_id DESC LIMIT 5
                """
            )
        ]
    return {
        **counts,
        "frequent_topics": frequent_topics,
        "support_requests": support_requests,
        "feedback": dict(feedback),
        "feedback_by_sentiment": feedback_by_sentiment,
        "unresolved_issues": unresolved,
        "customer_interactions": customer_interactions,
        "recent_activity": recent_activity,
        "analytics_mode": "rule-based demo analytics",
    }


def record_feedback(
    customer_id: str, rating: int, sentiment: str, comment: str
) -> dict | None:
    with connect() as connection:
        if not connection.execute(
            "SELECT 1 FROM customers WHERE customer_id = ?", (customer_id,)
        ).fetchone():
            return None
        cursor = connection.execute(
            """
            INSERT INTO feedback (customer_id, rating, sentiment, comment)
            VALUES (?, ?, ?, ?)
            """,
            (customer_id, rating, sentiment, comment.strip()),
        )
        row = connection.execute(
            "SELECT * FROM feedback WHERE feedback_id = ?", (cursor.lastrowid,)
        ).fetchone()
    return dict(row)
