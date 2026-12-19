from pathlib import Path

import streamlit as st

from frontend import (
    ai_chat,
    ai_insights,
    customer_memory,
    customers,
    dashboard,
    documents,
    settings,
)
from frontend.components import sidebar
from data.sample_data import CUSTOMERS, INITIAL_CHAT_MESSAGES, MEMORIES


ROOT = Path(__file__).parent

st.set_page_config(
    page_title="RecallX | Customer Memory",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_styles() -> None:
    css_path = ROOT / "frontend" / "assets" / "style.css"
    try:
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
    except OSError as exc:
        st.warning(f"The visual theme could not be loaded: {exc}")


def initialize_state() -> None:
    defaults = {
        "page": "Dashboard",
        "selected_customer": next(iter(CUSTOMERS)),
        "chat_messages": [message.copy() for message in INITIAL_CHAT_MESSAGES],
        "demo_memories": [dict(memory) for memory in MEMORIES],
        "memory_counter": 0,
        "profile_name": "Alex Morgan",
        "profile_email": "alex@recallx.demo",
        "theme_choice": "Lavender",
        "email_notifications": True,
        "weekly_digest": False,
        "share_usage_data": False,
        "memory_consent": True,
        "privacy_mode": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_theme_override() -> None:
    themes = {
        "Lavender": ("#7158d5", "#5a43bd", "#f5f2ff"),
        "Ocean": ("#287c9d", "#17637f", "#edf8fc"),
        "Midnight": ("#4e59b8", "#39449c", "#f0f1ff"),
    }
    primary, deep, tint = themes.get(st.session_state.theme_choice, themes["Lavender"])
    st.markdown(
        f"<style>:root{{--accent:{primary};--accent-deep:{deep};--accent-tint:{tint};}}</style>",
        unsafe_allow_html=True,
    )


def render_page(page: str) -> None:
    pages = {
        "Dashboard": dashboard.render,
        "Customers": customers.render,
        "AI Chat": ai_chat.render,
        "Customer Memory": customer_memory.render,
        "AI Insights": ai_insights.render,
        "Settings": settings.render,
        "Document Library": documents.render,
    }
    renderer = pages.get(page)
    if renderer is None:
        st.error("That page is unavailable. Choose a section from the sidebar.")
        return
    renderer()


load_styles()
initialize_state()
render_theme_override()
selected_page = sidebar.render()
render_page(selected_page)

