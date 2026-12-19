from datetime import datetime
from html import escape

import streamlit as st

from api_client import BackendError, api_delete, api_get, api_post
from frontend.components.header import render_page_header
from data.sample_data import CUSTOMERS as SAMPLE_CUSTOMERS


def _sample_history(customer: dict) -> list[dict[str, str]]:
    messages = []
    for conversation in reversed(customer["conversations"]):
        messages.extend(
            [
                {
                    "role": "user",
                    "content": f"Can you help me with {conversation['title'].lower()}?",
                    "timestamp": conversation["date"],
                },
                {
                    "role": "assistant",
                    "content": f"Simulated demo response: {conversation['summary']}",
                    "timestamp": conversation["date"],
                },
            ]
        )
    return messages


def _ensure_conversations(customers: dict[str, dict]) -> None:
    if "chat_conversations" in st.session_state:
        return

    conversations = {
        customer_id: _sample_history(customer)
        for customer_id, customer in customers.items()
    }

    # Keep messages from the earlier single-customer demo when upgrading in-session.
    legacy_messages = st.session_state.get("chat_messages", [])
    selected_id = st.session_state.get("selected_customer")
    if selected_id in conversations and len(legacy_messages) > 1:
        conversations[selected_id] = [message.copy() for message in legacy_messages]

    st.session_state.chat_conversations = conversations


def _demo_reply(prompt: str, customer: dict) -> str:
    lowered = prompt.lower()
    name = customer["name"]
    if any(word in lowered for word in ("order", "shipping", "delivery", "tracking", "shipment")):
        return (
            f"Simulated demo response: I’d be happy to help, {name}. "
            "I’d check the sample order status and share a clear delivery update. "
            "This is fictional guidance; no live order system is connected."
        )
    if any(
        phrase in lowered
        for phrase in (
            "previous issue", "previous problem", "issue", "problem", "support",
            "receipt", "not received", "billing error", "still broken",
        )
    ):
        latest = customer["conversations"][0]
        return (
            f"Simulated demo response: I’m sorry this has been a hassle, {name}. "
            f"Your sample history mentions “{latest['title']}.” "
            "I’d confirm what has already been tried and agree on a clear next update."
        )
    if any(
        phrase in lowered
        for phrase in ("product", "feature", "how does", "how do i use", "what does", "available")
    ):
        return (
            f"Simulated demo response: I can help explain that, {name}. "
            f"You’re on the {customer['plan']} sample plan. "
            "Tell me which product feature you’d like to explore."
        )
    return (
        f"Simulated demo response: Thanks for reaching out, {name}. "
        "I’d be glad to help. Could you share a little more about what you need?"
    )


def _clear_conversation(customer_id: str) -> None:
    st.session_state.chat_conversations[customer_id] = []


def _message_timestamp(value: str) -> str:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone().strftime("%I:%M %p")
    except (ValueError, AttributeError):
        return value


def _sample_customer(customer_id: str, record: dict) -> dict:
    sample = SAMPLE_CUSTOMERS.get(customer_id, {})
    return {
        **sample,
        **record,
        "initials": sample.get(
            "initials",
            "".join(part[0] for part in record.get("name", "Customer").split()[:2]).upper(),
        ),
        "avatar_color": sample.get("avatar_color", "avatar-lilac"),
        "tags": record.get("preferences") or sample.get("tags", []),
        "conversations": sample.get("conversations", []),
    }


def _render_message(message: dict[str, str]) -> None:
    role = message["role"]
    text = message["content"]
    is_grok_response = role == "assistant" and text.startswith("Grok: ")
    if is_grok_response:
        text = text[len("Grok: "):]
    content = escape(text).replace("\n", "<br>")
    role_label = (
        "You"
        if role == "user"
        else "RecallX · Grok" if is_grok_response else "RecallX · demo"
    )
    avatar = "You" if role == "user" else "✦"
    st.markdown(
        f'<div class="chat-message-row {role}">'
        f'<div class="chat-message-avatar {role}">{avatar}</div>'
        f'<div class="chat-message-content {role}">'
        f'<div class="chat-message-meta"><strong>{role_label}</strong>'
        f'<span>{escape(message["timestamp"])}</span></div>'
        f'<div class="chat-bubble {role}">{content}</div>'
        "</div></div>",
        unsafe_allow_html=True,
    )


def render() -> None:
    render_page_header(
        "RECALLX ASSISTANT",
        "Customer conversations",
        "A little more context makes every reply feel personal.",
    )

    try:
        customer_records = api_get("/customers")
        backend_online = True
    except BackendError as exc:
        customer_records = [
            {"customer_id": key, **record}
            for key, record in SAMPLE_CUSTOMERS.items()
        ]
        backend_online = False
        st.warning(f"{exc} Chat messages will use session-only demo storage.")
    customers = {
        item["customer_id"]: _sample_customer(item["customer_id"], item)
        for item in customer_records
    }
    _ensure_conversations(customers)
    customer_ids = list(customers)
    if st.session_state.selected_customer not in customer_ids:
        st.session_state.selected_customer = customer_ids[0]
    selected_id = st.selectbox(
        "Select a customer",
        customer_ids,
        index=customer_ids.index(st.session_state.selected_customer),
        format_func=lambda customer_id: f'{customers[customer_id]["name"]} · {customer_id}',
        key="selected_customer",
    )
    customer = customers[selected_id]
    if backend_online:
        try:
            conversation_data = api_get(f"/customers/{selected_id}/conversations")
            messages = [
                {
                    "role": item["role"],
                    "content": item["message"],
                    "timestamp": _message_timestamp(item["created_at"]),
                }
                for item in conversation_data.get("messages", [])
            ]
        except BackendError as exc:
            backend_online = False
            st.warning(f"{exc} Showing this customer's session-only conversation.")
            messages = st.session_state.chat_conversations[selected_id]
    else:
        messages = st.session_state.chat_conversations[selected_id]

    chat_column, info_column = st.columns([1.8, 1], gap="large")
    with chat_column:
        st.markdown(
            f'<div class="chat-panel-head"><div class="assistant-avatar">✦</div>'
            f'<div><strong>RecallX Assistant</strong>'
            f'<small><i></i> {"Database history" if backend_online else "Session-only demo"} · '
            f'Chatting about {escape(customer["name"])}</small></div>'
            '<span class="demo-label">GROK / DEMO</span></div>'
            '<div class="chat-disclaimer">Grok runs through the local backend only when XAI_API_KEY is configured. '
            'Otherwise, RecallX uses a clearly labeled rule-based demo response.</div>',
            unsafe_allow_html=True,
        )
        warning = st.session_state.get("chat_provider_warning")
        warning_customer = st.session_state.get("chat_provider_warning_customer")
        if warning and warning_customer == selected_id:
            st.warning(warning)

        if not messages:
            st.markdown(
                '<div class="chat-empty"><div class="chat-empty-icon">✦</div>'
                '<strong>A fresh conversation</strong>'
                f'<span>Start a conversation with {escape(customer["name"])}’s demo assistant.</span>'
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown('<div class="chat-history-label">PREVIOUS CONVERSATION</div>', unsafe_allow_html=True)
            for message in messages:
                _render_message(message)

        with st.form("chat_composer", clear_on_submit=True):
            input_col, send_col = st.columns([5, 1])
            with input_col:
                prompt = st.text_input(
                    "Your message",
                    placeholder=f"Ask something about {customer['name']}…",
                    label_visibility="collapsed",
                )
            with send_col:
                submitted = st.form_submit_button("Send  ↑", type="primary", use_container_width=True)

        if submitted:
            if not prompt.strip():
                st.warning("Type a message before sending.")
            else:
                timestamp = datetime.now().strftime("%I:%M %p")
                if backend_online:
                    try:
                        with st.spinner("Preparing a Grok or demo response…"):
                            result = api_post(
                                "/chat",
                                json={
                                    "customer_id": selected_id,
                                    "message": prompt.strip(),
                                    "allow_grok": st.session_state.get("memory_consent", True),
                                },
                            )
                        st.session_state.chat_provider_warning = result.get("warning")
                        st.session_state.chat_provider_warning_customer = selected_id
                        st.rerun()
                    except BackendError as exc:
                        st.error(f"Could not send this message to the backend: {exc}")
                else:
                    messages.append(
                        {"role": "user", "content": prompt.strip(), "timestamp": timestamp}
                    )
                    messages.append(
                        {
                            "role": "assistant",
                            "content": _demo_reply(prompt.strip(), customer),
                            "timestamp": datetime.now().strftime("%I:%M %p"),
                        }
                    )
                    st.session_state.chat_conversations[selected_id] = messages
                    st.rerun()

        if st.button(
            "Clear this customer's conversation",
            key="clear_chat",
            type="secondary",
            disabled=not messages,
        ):
            if backend_online:
                try:
                    api_delete(f"/customers/{selected_id}/conversations")
                except BackendError as exc:
                    st.error(f"Could not clear database history: {exc}")
                else:
                    st.rerun()
            else:
                _clear_conversation(selected_id)
                st.rerun()

    with info_column:
        st.markdown(
            f'<div class="customer-info-card">'
            f'<div class="customer-info-cover"></div>'
            f'<div class="customer-info-body">'
            f'<div class="customer-info-avatar {customer["avatar_color"]}">{escape(customer["initials"])}</div>'
            f'<div class="customer-info-status"><i></i>{escape(customer["status"])}</div>'
            f'<h2>{escape(customer["name"])}</h2>'
            f'<p>{escape(customer.get("role", ""))} at {escape(customer.get("company", ""))}</p>'
            '<div class="customer-info-divider"></div>'
            f'<div class="customer-info-detail"><span>Customer ID</span><strong>{escape(selected_id)}</strong></div>'
            f'<div class="customer-info-detail"><span>Email</span><strong>{escape(customer.get("email", ""))}</strong></div>'
            f'<div class="customer-info-detail"><span>Plan</span><strong>{escape(customer.get("plan", ""))}</strong></div>'
            '<div class="customer-info-divider"></div>'
            '<div class="customer-history-heading">RECENT TOUCHPOINTS</div>'
            + "".join(
                f'<div class="customer-touchpoint"><strong>{escape(item["title"])}</strong>'
                f'<span>{escape(item["date"])}</span></div>'
                for item in customer["conversations"][:3]
            )
            + "</div></div>",
            unsafe_allow_html=True,
        )

