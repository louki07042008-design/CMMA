from html import escape

import streamlit as st

from api_client import BackendError, api_get, api_post, api_put
from frontend.components.header import render_page_header
from data.sample_data import CUSTOMERS as SAMPLE_CUSTOMERS


AVATAR_COLORS = ("avatar-lilac", "avatar-peach", "avatar-blue")


def _initials(name: str) -> str:
    return "".join(part[0] for part in name.split()[:2]).upper() or "C"


def _sync_customer_selection() -> None:
    customer_id = st.session_state.customer_picker
    st.session_state.selected_customer = customer_id
    st.session_state.customer_last_selection = customer_id


def _conversations_from_api(customer_id: str) -> list[dict]:
    result = api_get(f"/customers/{customer_id}/conversations")
    messages = result.get("messages", [])
    entries = []
    seen = set()
    for message in messages:
        exchange_id = message["exchange_id"]
        if exchange_id in seen or message["role"] != "user":
            continue
        seen.add(exchange_id)
        assistant = next(
            (
                item for item in messages
                if item["exchange_id"] == exchange_id and item["role"] == "assistant"
            ),
            {},
        )
        entries.append(
            {
                "channel": "Demo conversation",
                "date": message["created_at"],
                "title": message["message"][:90],
                "summary": message.get("summary") or assistant.get("message", ""),
                "topic": "Customer conversation",
                "sentiment": "Neutral",
            }
        )
    return list(reversed(entries))


def _profile(customer_id: str, customer: dict, index: int, online: bool) -> dict:
    sample = SAMPLE_CUSTOMERS.get(customer_id, {})
    record = {**sample, **customer}
    record.setdefault("initials", _initials(record.get("name", "Customer")))
    record.setdefault("avatar_color", AVATAR_COLORS[index % len(AVATAR_COLORS)])
    record.setdefault("tags", record.get("preferences", []))
    record.setdefault("preferences", record.get("tags", []))
    if online:
        record["conversations"] = _conversations_from_api(customer_id)
    else:
        record.setdefault("conversations", [])
    return record


def _create_customer() -> None:
    with st.expander("＋  Add a customer", expanded=False):
        with st.form("create_customer_form", clear_on_submit=True):
            name = st.text_input("Customer name", max_chars=120)
            email = st.text_input("Email", max_chars=254)
            company = st.text_input("Company", max_chars=120)
            role = st.text_input("Role", max_chars=120)
            plan = st.text_input("Plan", max_chars=80)
            submitted = st.form_submit_button("Create customer", type="primary")
        if submitted:
            if not name.strip():
                st.warning("Enter a customer name.")
                return
            try:
                created = api_post(
                    "/customers",
                    json={
                        "name": name.strip(),
                        "email": email.strip(),
                        "company": company.strip(),
                        "role": role.strip(),
                        "plan": plan.strip(),
                    },
                )
                st.session_state.selected_customer = created["customer_id"]
                st.session_state.customer_picker = created["customer_id"]
                st.session_state.customer_last_selection = created["customer_id"]
                st.success(f'Created {created["name"]}.')
                st.rerun()
            except BackendError as exc:
                st.error(f"Could not create customer: {exc}")


def render() -> None:
    render_page_header(
        "RELATIONSHIPS",
        "Your customers",
        "Customer profiles loaded from the local RecallX database.",
    )
    try:
        customers = api_get("/customers")
        backend_online = True
    except BackendError as exc:
        customers = [
            {"customer_id": key, **value}
            for key, value in SAMPLE_CUSTOMERS.items()
        ]
        backend_online = False
        st.warning(f"{exc} Showing the fictional sample profiles in read-only mode.")
    if not customers:
        st.info("There are no customers yet. Add a customer when the backend is available.")
        _create_customer()
        return

    customer_map = {item["customer_id"]: item for item in customers}
    query = st.text_input(
        "Search customers",
        placeholder="Search by name, email or customer ID…",
        key="customer_search",
    )
    matching = [
        item for item in customers
        if query.lower() in " ".join(
            (
                item["customer_id"],
                item.get("name", ""),
                item.get("email", ""),
                item.get("company", ""),
            )
        ).lower()
    ]
    if not matching:
        st.info("No customers match that search. Try another name, email or ID.")
        _create_customer()
        return

    customer_ids = [item["customer_id"] for item in matching]
    current = st.session_state.get("selected_customer", customer_ids[0])
    last_selection = st.session_state.get("customer_last_selection")
    if current in customer_ids and last_selection != current:
        st.session_state.customer_picker = current
    elif st.session_state.get("customer_picker") not in customer_ids:
        st.session_state.customer_picker = customer_ids[0]
    selected_id = st.selectbox(
        "Select a customer profile",
        customer_ids,
        format_func=lambda value: f'{customer_map[value]["name"]} · {value}',
        key="customer_picker",
        on_change=_sync_customer_selection,
    )
    st.session_state.selected_customer = selected_id
    st.session_state.customer_last_selection = selected_id
    customer = _profile(
        selected_id,
        customer_map[selected_id],
        customer_ids.index(selected_id),
        backend_online,
    )

    left, right = st.columns([0.95, 1.55], gap="large")
    with left:
        st.markdown(
            f'<div class="profile-card"><div class="profile-cover"></div>'
            f'<div class="profile-body"><div class="profile-avatar {customer["avatar_color"]}">{escape(customer["initials"])}</div>'
            f'<div class="profile-status"><i></i> {escape(customer.get("status", "Active customer"))}</div>'
            f'<h2>{escape(customer["name"])}</h2><p>{escape(customer.get("role", ""))} at {escape(customer.get("company", ""))}</p>'
            f'<div class="profile-divider"></div><div class="profile-detail"><span>Customer ID</span><strong>{escape(selected_id)}</strong></div>'
            f'<div class="profile-detail"><span>Email</span><strong>{escape(customer.get("email", "Not provided"))}</strong></div>'
            f'<div class="profile-detail"><span>Plan</span><strong>{escape(customer.get("plan", "Not set"))}</strong></div>'
            f'<div class="profile-tags">{"".join(f"<span>{escape(str(tag))}</span>" for tag in customer.get("tags", []))}</div>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
        with st.expander("Edit customer details"):
            with st.form(f"edit_customer_{selected_id}"):
                name = st.text_input("Name", value=customer.get("name", ""))
                email = st.text_input("Email", value=customer.get("email", ""))
                company = st.text_input("Company", value=customer.get("company", ""))
                role = st.text_input("Role", value=customer.get("role", ""))
                plan = st.text_input("Plan", value=customer.get("plan", ""))
                status = st.text_input("Status", value=customer.get("status", "Active customer"))
                saved = st.form_submit_button("Save customer", type="primary")
            if saved:
                try:
                    updated = api_put(
                        f"/customers/{selected_id}",
                        json={
                            "name": name,
                            "email": email,
                            "company": company,
                            "role": role,
                            "plan": plan,
                            "status": status,
                        },
                    )
                    st.success(f'Updated {updated["name"]}.')
                    st.rerun()
                except BackendError as exc:
                    st.error(f"Could not update this customer: {exc}")

    with right:
        st.markdown(
            '<div class="section-heading"><div><h2>Conversation history</h2>'
            '<p>Persisted touchpoints for this customer.</p></div></div>',
            unsafe_allow_html=True,
        )
        conversations = customer.get("conversations", [])
        if not conversations:
            st.info("No conversations have been recorded for this customer.")
        for conversation in conversations:
            sentiment_class = conversation.get("sentiment", "Neutral").lower().replace(" ", "-")
            st.markdown(
                f'<div class="conversation-card"><div class="conversation-top"><span class="conversation-type">'
                f'{escape(str(conversation.get("channel", "Conversation")))}</span><span class="conversation-date">'
                f'{escape(str(conversation.get("date", "")))}</span></div>'
                f'<strong>{escape(str(conversation.get("title", "Customer interaction")))}</strong>'
                f'<p>{escape(str(conversation.get("summary", "")))}</p>'
                f'<div class="conversation-foot"><span>◈ {escape(str(conversation.get("topic", "Customer interaction")))}</span>'
                f'<span class="sentiment {sentiment_class}">{escape(str(conversation.get("sentiment", "Neutral")))}</span></div></div>',
                unsafe_allow_html=True,
            )
        st.button(
            "Open this customer's chat  →",
            type="primary",
            key="customer_open_chat",
            on_click=lambda: st.session_state.update(page="AI Chat"),
        )
    _create_customer()
