import streamlit as st


PAGES = [
    "Dashboard",
    "Customers",
    "AI Chat",
    "Customer Memory",
    "AI Insights",
    "Settings",
    "Document Library",
]

ICONS = {
    "Dashboard": "⌂",
    "Customers": "♙",
    "AI Chat": "✦",
    "Customer Memory": "◈",
    "AI Insights": "⌁",
    "Settings": "⚙",
    "Document Library": "▤",
}


def render() -> str:
    with st.sidebar:
        st.markdown(
            """
            <div class="brand-lockup">
                <div class="brand-mark">✦</div>
                <div>
                    <div class="brand-name">Recall<span>X</span></div>
                    <div class="brand-caption">CUSTOMER MEMORY</div>
                </div>
            </div>
            <div class="sidebar-tagline">Your Intelligent Customer<br>Memory Agent.</div>
            <div class="sidebar-label">WORKSPACE</div>
            """,
            unsafe_allow_html=True,
        )
        current = st.session_state.get("page", "Dashboard")
        selected = st.radio(
            "Workspace navigation",
            PAGES,
            index=PAGES.index(current) if current in PAGES else 0,
            format_func=lambda page: f"{ICONS[page]}   {page}",
            label_visibility="collapsed",
            key="page",
        )
        st.markdown(
            """
            <div class="sidebar-bottom">
                <div class="demo-status"><span class="status-dot"></span> Demo environment</div>
                <div class="sidebar-user">
                    <div class="avatar avatar-purple">AM</div>
                    <div><strong>Alex Morgan</strong><small>Workspace admin</small></div>
                    <span class="user-menu">···</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return selected

