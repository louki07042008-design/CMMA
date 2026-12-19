from datetime import datetime
from html import escape

import pandas as pd
import streamlit as st

from api_client import BackendError, api_get
from frontend.components.cards import render_metric_card
from data.sample_data import ACTIVITIES, CUSTOMERS, MEMORIES


def _go_to(page: str) -> None:
    st.session_state.page = page


def render() -> None:
    profile_name = st.session_state.get("profile_name", "Alex Morgan").strip()
    first_name = escape(profile_name.split()[0] if profile_name else "there")
    sample_customer_interactions = [
        {
            "customer_id": customer_id,
            "name": customer["name"],
            "interactions": len(customer["conversations"]),
        }
        for customer_id, customer in CUSTOMERS.items()
    ]
    try:
        overview = api_get("/analytics/overview")
        backend_online = True
    except BackendError as exc:
        overview = {
            "customers": len(CUSTOMERS),
            "documents": 0,
            "conversations": sum(
                len(customer["conversations"]) for customer in CUSTOMERS.values()
            ),
            "memories": len(st.session_state.get("demo_memories", MEMORIES)),
            "customer_interactions": sample_customer_interactions,
            "recent_activity": [],
        }
        backend_online = False
        st.warning(f"{exc} Showing the fictional sample overview.")
    customers_count = overview["customers"]
    conversation_count = overview["conversations"]
    memory_count = overview["memories"]
    document_count = overview["documents"]
    source_label = "SQLite database" if backend_online else "Sample fallback"
    st.markdown(
        """
        <div class="eyebrow">OVERVIEW <span class="eyebrow-line"></span></div>
        <div class="page-heading-row">
            <div><h1>Good morning, """ + first_name + """ <span class="wave">✦</span></h1>
            <p class="page-subtitle">Here’s what’s happening with your customer relationships today.</p></div>
            <div class="date-pill">◷ &nbsp; """ + datetime.now().strftime("%A, %B %d") + """</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-banner"><div><div class="hero-kicker">YOUR CUSTOMER MEMORY, AT A GLANCE</div>'
        '<div class="hero-title">Every conversation makes<br>your relationships smarter.</div>'
        '<div class="hero-copy">RecallX connects customer context, documents and conversations in a local demo. '
        'Use fictional data; optional Grok requests send the selected context to xAI.</div></div>'
        '<div class="hero-art"><div class="orbit orbit-one"></div><div class="orbit orbit-two"></div>'
        '<div class="hero-spark">✦</div><div class="hero-node node-a">♡</div>'
        '<div class="hero-node node-b">◉</div><div class="hero-node node-c">✧</div></div></div>',
        unsafe_allow_html=True,
    )

    metric_cols = st.columns(4)
    metric_details = [
        ("Customer interactions", conversation_count, "Stored conversation exchanges", "purple", "▤"),
        ("Total customers", customers_count, "Customer records", "blue", "♙"),
        ("Stored memories", memory_count, "Customer memory records", "peach", "◈"),
        ("Documents", document_count, "Processed documents", "green", "▤"),
    ]
    for col, (label, value, delta, color, icon) in zip(metric_cols, metric_details):
        with col:
            render_metric_card(label, value, delta, color, icon, source_label)

    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown('<div class="section-heading"><div><h2>Recent activity</h2>'
                    '<p>Stay up to date with your customer conversations.</p></div></div>', unsafe_allow_html=True)
        recent = overview.get("recent_activity") or []
        if not recent:
            recent = ACTIVITIES
        for item in recent:
            customer_id = item.get("customer_id", "")
            customer = CUSTOMERS.get(customer_id, {})
            customer_name = item.get("customer", customer.get("name", "Customer"))
            initials = item.get("initials", customer.get("initials", "C"))
            avatar_color = item.get("color", customer.get("avatar_color", "avatar-lilac"))
            action = item.get("action", "had a recorded interaction")
            detail = item.get("detail", item.get("summary", "Sample customer activity"))
            time_label = item.get("time", item.get("created_at", ""))
            st.markdown(
                f'<div class="activity-row"><div class="activity-avatar {avatar_color}">{escape(str(initials))}</div>'
                f'<div class="activity-text"><strong>{escape(str(customer_name))}</strong> '
                f'<span>{escape(str(action))}</span><small>{escape(str(detail))}</small></div>'
                f'<div class="activity-time">{escape(str(time_label))}</div></div>',
                unsafe_allow_html=True,
            )
        st.button(
            "View all customers  →",
            key="dashboard_view_customers",
            type="secondary",
            on_click=_go_to,
            args=("Customers",),
        )

    with right:
        st.markdown('<div class="section-heading"><div><h2>Quick actions</h2>'
                    '<p>Pick up right where you left off.</p></div></div>', unsafe_allow_html=True)
        actions = [
            ("✦", "Start a conversation", "Chat with your AI memory agent", "AI Chat"),
            ("♙", "Explore customers", "Review profiles and history", "Customers"),
            ("◈", "Browse memories", "Find what matters to customers", "Customer Memory"),
            ("▤", "Open document library", "Upload and search sample documents", "Document Library"),
        ]
        for index, (icon, title, caption, target) in enumerate(actions):
            st.markdown(
                f'<div class="quick-action"><div class="quick-icon">{icon}</div>'
                f'<div><strong>{title}</strong><small>{caption}</small></div></div>',
                unsafe_allow_html=True,
            )
            st.button(
                f"Open {title.lower()} →",
                key=f"quick_{index}",
                type="tertiary",
                on_click=_go_to,
                args=(target,),
            )

        st.markdown(
            '<div class="agent-card"><div class="agent-card-top"><span class="agent-orb">✦</span>'
            f'<span class="demo-label">{"API CONNECTED" if backend_online else "OFFLINE SAMPLE"}</span></div>'
            '<strong>Your RecallX demo is ready</strong>'
            '<p>Chat uses Grok when configured; otherwise it returns a labeled rule-based demo response.</p>'
            f'<div class="agent-card-foot">DATABASE <b>{"Connected" if backend_online else "Not connected"}</b></div></div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="section-heading spaced"><div><h2>Customer interaction overview</h2>'
        '<p>Conversation history grouped by customer.</p></div></div>',
        unsafe_allow_html=True,
    )
    interaction_items = overview.get("customer_interactions", [])
    if interaction_items:
        interaction_frame = pd.DataFrame(
            [
                {
                    "Customer": item.get("name", item.get("customer", "Customer")),
                    "Interactions": item.get("interactions", 0),
                }
                for item in interaction_items
            ]
        )
        st.bar_chart(
            interaction_frame,
            x="Customer",
            y="Interactions",
            color="#7158d5",
        )
    else:
        st.info("No customer interactions have been recorded yet.")

