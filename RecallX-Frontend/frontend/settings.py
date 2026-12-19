import streamlit as st

from api_client import BackendError, api_get, api_post
from frontend.components.header import render_page_header
from data.sample_data import CUSTOMERS, MEMORIES


def _reset_demo() -> None:
    try:
        api_post("/admin/reset-demo-data", json={"confirm": True})
    except BackendError as exc:
        st.session_state.reset_error = str(exc)
        return

    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": "Hi Alex! I’m your **RecallX demo assistant**. I can help you explore sample customer context and suggest thoughtful next steps. What would you like to know?",
            "timestamp": "09:41 AM",
        }
    ]
    st.session_state.profile_name = "Alex Morgan"
    st.session_state.profile_email = "alex@recallx.demo"
    st.session_state.theme_choice = "Lavender"
    st.session_state.email_notifications = True
    st.session_state.weekly_digest = False
    st.session_state.share_usage_data = False
    st.session_state.privacy_mode = False
    st.session_state.memory_consent = True
    st.session_state.chat_conversations = {
        customer_id: [] for customer_id in CUSTOMERS
    }
    st.session_state.demo_memories = [dict(memory) for memory in MEMORIES]
    st.session_state.memory_counter = 0
    for key in (
        "memory_search",
        "memory_category_filter",
        "memory_customer_id",
        "add_memory_title",
        "add_memory_description",
        "add_memory_category",
    ):
        st.session_state.pop(key, None)
    st.session_state.reset_notice = True
    st.session_state.reset_confirmation_reset = True
    st.session_state.pop("reset_error", None)


def render() -> None:
    if st.session_state.pop("reset_confirmation_reset", False):
        st.session_state.reset_confirmation = False
    render_page_header(
        "PREFERENCES",
        "Settings",
        "Make RecallX feel like your workspace.",
    )
    if st.session_state.pop("reset_notice", False):
        st.success("Demo data has been restored and workspace preferences reset for this session.")
    if error := st.session_state.pop("reset_error", None):
        st.error(f"Could not reset backend demo data: {error}")
    try:
        backend_health = api_get("/health")
        grok_status = (
            "Grok credential configured"
            if backend_health["grok_configured"]
            else "Grok disabled; demo replies active"
        )
        st.success(
            f'Database connected · {backend_health["mode"]} mode · {grok_status}'
        )
    except BackendError as exc:
        st.warning(f"Database status: {exc}")

    left, right = st.columns([1.3, 0.85], gap="large")
    with left:
        st.markdown('<div class="settings-card"><div class="settings-card-heading"><span class="settings-icon">♙</span>'
                    '<div><h2>Profile</h2><p>How you appear in this demo workspace.</p></div></div>', unsafe_allow_html=True)
        with st.form("profile_settings"):
            name = st.text_input("Full name", value=st.session_state.profile_name)
            email = st.text_input("Email address", value=st.session_state.profile_email)
            if st.form_submit_button("Save profile", type="primary"):
                if not name.strip() or not email.strip() or "@" not in email:
                    st.error("Please enter a name and a valid email address.")
                else:
                    st.session_state.profile_name = name.strip()
                    st.session_state.profile_email = email.strip()
                    st.success("Profile saved for this demo session.")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="settings-card"><div class="settings-card-heading"><span class="settings-icon">◉</span>'
                    '<div><h2>Appearance</h2><p>Choose an accent color for your workspace.</p></div></div>', unsafe_allow_html=True)
        st.selectbox("Workspace theme", ["Lavender", "Ocean", "Midnight"], key="theme_choice")
        st.markdown('<small class="setting-hint">Your theme is applied immediately and only affects this browser session.</small></div>',
                    unsafe_allow_html=True)

        st.markdown('<div class="settings-card"><div class="settings-card-heading"><span class="settings-icon">♧</span>'
                    '<div><h2>Notifications</h2><p>Choose which demo updates you want to see.</p></div></div>', unsafe_allow_html=True)
        st.toggle("Email notifications", key="email_notifications", help="Show customer activity notification preferences.")
        st.toggle("Weekly activity digest", key="weekly_digest", help="Include a weekly activity summary in the demo.")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="settings-card"><div class="settings-card-heading"><span class="settings-icon">⌑</span>'
                    '<div><h2>Privacy & memory</h2><p>Demonstration controls for customer consent.</p></div></div>', unsafe_allow_html=True)
        st.toggle("Share anonymous usage data", key="share_usage_data")
        st.toggle(
            "Privacy mode",
            key="privacy_mode",
            help="Illustrative preference; selected customer context is sent to xAI when Grok is configured.",
        )
        st.toggle("Memory consent enabled", key="memory_consent", help="Sample control for consent-aware memory.")
        st.markdown('<small class="setting-hint">These controls are illustrative. When Grok is configured, selected customer context is sent to xAI; use fictional demo records only.</small></div>',
                    unsafe_allow_html=True)

    with right:
        st.markdown('<div class="settings-aside"><div class="settings-aside-icon">✦</div><div class="aside-eyebrow">RECALLX WORKSPACE</div>'
                    '<h2>A thoughtful memory<br>starts with trust.</h2><p>Workspace preferences stay in this Streamlit session; customer records persist in local SQLite.</p>'
                    '<div class="aside-feature">✓ &nbsp; Local-only FastAPI and SQLite</div>'
                    '<div class="aside-feature">✓ &nbsp; Fictional sample data</div>'
                    '<div class="aside-feature">✓ &nbsp; Optional backend-only Grok integration</div></div>',
                    unsafe_allow_html=True)
        st.markdown('<div class="settings-card danger-card"><div class="settings-card-heading">'
                    '<span class="settings-icon danger-icon">↻</span><div><h2>Reset demo</h2>'
                    '<p>Clear chats and added memories; restore the sample workspace.</p></div></div>', unsafe_allow_html=True)
        st.checkbox(
            "I understand this restores the sample records and clears added data.",
            key="reset_confirmation",
        )
        st.button(
            "Clear demo data",
            type="secondary",
            disabled=not st.session_state.reset_confirmation,
            use_container_width=True,
            on_click=_reset_demo,
        )
        st.markdown('</div>', unsafe_allow_html=True)

