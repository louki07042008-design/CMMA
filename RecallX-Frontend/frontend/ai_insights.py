from collections import Counter
from html import escape

import pandas as pd
import streamlit as st

from api_client import BackendError, api_get
from frontend.components.header import render_page_header
from data.sample_data import CUSTOMERS


def _sample_analytics() -> dict:
    interactions = [
        {
            "customer_id": customer_id,
            "customer": customer["name"],
            "topic": item["topic"],
            "sentiment": item["sentiment"],
            "title": item["title"],
            "summary": item["summary"],
            "date": item["date"],
        }
        for customer_id, customer in CUSTOMERS.items()
        for item in customer["conversations"]
    ]
    topic_counts = Counter(item["topic"] for item in interactions)
    sentiment_counts = Counter(item["sentiment"] for item in interactions)
    unresolved = [
        {
            "customer": item["customer"],
            "topic": item["topic"],
            "description": item["summary"],
            "created_at": item["date"],
            "status": "open",
        }
        for item in interactions
        if "attention" in item["sentiment"].lower()
    ]
    return {
        "customers": len(CUSTOMERS),
        "documents": 0,
        "conversations": len(interactions),
        "memories": 6,
        "support_tickets": len(unresolved),
        "frequent_topics": [
            {"topic": topic, "count": count}
            for topic, count in topic_counts.most_common()
        ],
        "support_requests": [
            {"topic": item["topic"], "status": "open", "count": 1}
            for item in unresolved
        ],
        "feedback": {
            "count": len(interactions),
            "average_rating": 4.0,
        },
        "feedback_by_sentiment": [
            {"sentiment": label, "count": count}
            for label, count in sentiment_counts.items()
        ],
        "unresolved_issues": unresolved,
        "customer_interactions": [
            {
                "customer_id": customer_id,
                "name": customer["name"],
                "interactions": len(customer["conversations"]),
            }
            for customer_id, customer in CUSTOMERS.items()
        ],
        "recent_activity": [
            {
                "customer_id": item["customer_id"],
                "customer": item["customer"],
                "summary": item["summary"],
                "created_at": item["date"],
            }
            for item in interactions[:5]
        ],
        "analytics_mode": "sample fallback",
    }


def render() -> None:
    try:
        overview = api_get("/analytics/overview")
    except BackendError as exc:
        overview = _sample_analytics()
        st.warning(f"{exc} Showing rule-based analytics from fictional sample records.")

    render_page_header(
        "DATABASE ANALYTICS",
        "Customer insights",
        "Topics, support signals and activity calculated from RecallX records.",
    )
    st.info("Analytics use database rules and counts; Grok is optional for customer chat only.")

    sentiment = {
        item["sentiment"]: item["count"]
        for item in overview.get("feedback_by_sentiment", [])
    }
    positive = sentiment.get("Positive", 0)
    feedback_count = overview.get("feedback", {}).get("count", 0)
    positive_share = round(positive * 100 / feedback_count) if feedback_count else 0
    support_requests = overview.get("support_requests", [])
    unresolved = overview.get("unresolved_issues", [])

    summary = st.columns(4)
    metrics = [
        ("Customer interactions", overview.get("conversations", 0), "Persisted conversation exchanges", "purple"),
        ("Documents", overview.get("documents", 0), "Stored and processed", "blue"),
        ("Average feedback", overview.get("feedback", {}).get("average_rating", 0), "Out of 5 · sample ratings", "green"),
        ("Unresolved issues", len(unresolved), "Open support indicators", "peach"),
    ]
    for column, (label, value, caption, color) in zip(summary, metrics):
        with column:
            st.markdown(
                f'<div class="insight-stat"><span class="insight-stat-label">{label}</span>'
                f'<strong class="{color}">{value}</strong><small>{caption}</small></div>',
                unsafe_allow_html=True,
            )

    left, right = st.columns([1.2, 1], gap="large")
    with left:
        st.markdown(
            '<div class="section-heading"><div><h2>Frequently discussed topics</h2>'
            '<p>Topic counts from saved memory and sample conversation records.</p></div></div>',
            unsafe_allow_html=True,
        )
        topics = overview.get("frequent_topics", [])
        if topics:
            topic_frame = pd.DataFrame(
                [
                    {"Topic": item["topic"], "Mentions": item["count"]}
                    for item in topics
                ]
            )
            st.bar_chart(topic_frame, x="Topic", y="Mentions", color="#7158d5")
        else:
            st.caption("No topics have been recorded yet.")

        st.markdown(
            '<div class="section-heading spaced"><div><h2>Interactions by customer</h2>'
            '<p>Persisted exchanges grouped by customer.</p></div></div>',
            unsafe_allow_html=True,
        )
        customer_counts = overview.get("customer_interactions", [])
        if customer_counts:
            customer_frame = pd.DataFrame(
                [
                    {
                        "Customer": item["name"],
                        "Interactions": item["interactions"],
                    }
                    for item in customer_counts
                ]
            )
            st.bar_chart(
                customer_frame,
                x="Customer",
                y="Interactions",
                color="#9b87eb",
            )
        else:
            st.caption("No customer interactions have been recorded yet.")

    with right:
        st.markdown(
            '<div class="section-heading"><div><h2>Customer satisfaction</h2>'
            '<p>Feedback stored in the local database.</p></div></div>',
            unsafe_allow_html=True,
        )
        sentiment_rows = [
            ("Positive", positive, "sentiment-positive"),
            ("Neutral", sentiment.get("Neutral", 0), "sentiment-neutral"),
            ("Needs attention", sentiment.get("Needs attention", 0), "sentiment-attention"),
        ]
        for label, count, css_class in sentiment_rows:
            share = round(count * 100 / feedback_count) if feedback_count else 0
            st.markdown(
                f'<div class="sentiment-row"><div><strong>{label}</strong>'
                f'<small>{count} feedback records</small></div>'
                f'<div class="sentiment-bar"><i class="{css_class}" style="width:{share}%"></i></div>'
                f'<b>{share}%</b></div>',
                unsafe_allow_html=True,
            )
        st.caption(f"{positive_share}% positive sentiment in the recorded feedback.")

        st.markdown(
            '<div class="section-heading spaced"><div><h2>Support requests & open issues</h2>'
            '<p>Repeated requests and unresolved ticket records.</p></div></div>',
            unsafe_allow_html=True,
        )
        if support_requests:
            for item in support_requests:
                st.markdown(
                    f'<div class="faq-row"><span class="faq-mark">↻</span>'
                    f'<strong>{escape(str(item["topic"]))}</strong><small>{int(item["count"])} · '
                    f'{escape(str(item["status"]))}</small></div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No support requests have been recorded.")
        if unresolved:
            for issue in unresolved:
                st.markdown(
                    f'<div class="issue-card"><div class="issue-mark">!</div><div>'
                    f'<strong>{escape(str(issue.get("topic", "Support request")))}</strong>'
                    f'<p>{escape(str(issue.get("customer", issue.get("customer_id", "Customer"))))} · '
                    f'{escape(str(issue.get("created_at", "")))}</p>'
                    f'<span>{escape(str(issue.get("description", "Open sample support request")))}</span></div></div>',
                    unsafe_allow_html=True,
                )
        elif not support_requests:
            st.success("No open issues are flagged in the current dataset.")

    st.markdown(
        '<div class="section-heading spaced"><div><h2>Customer activity & suggested actions</h2>'
        '<p>Recent persisted activity and practical support follow-ups.</p></div></div>',
        unsafe_allow_html=True,
    )
    recent = overview.get("recent_activity", [])
    if not recent:
        recent = [
            {"customer_id": key, "customer": value["name"], "summary": value["conversations"][0]["summary"],
             "created_at": value["conversations"][0]["date"]}
            for key, value in CUSTOMERS.items()
        ]
    activity_columns = st.columns(3, gap="medium")
    for column, item in zip(activity_columns, recent[:3]):
        customer_name = item.get("customer", "Customer")
        action = (
            "Review the open ticket and record the next follow-up."
            if any(issue.get("customer_id") == item.get("customer_id") for issue in unresolved)
            else "Continue the conversation and capture any new preferences."
        )
        with column:
            st.markdown(
                f'<div class="activity-summary-card"><span class="activity-summary-id">'
                f'{escape(str(item.get("customer_id", "")))}</span><h3>{escape(str(customer_name))}</h3>'
                f'<strong>Recent interaction</strong><p>{escape(str(item.get("summary", "")))}</p>'
                f'<div class="activity-summary-action">Suggested action: {action}</div></div>',
                unsafe_allow_html=True,
            )
