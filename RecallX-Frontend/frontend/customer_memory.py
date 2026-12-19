from datetime import datetime
from html import escape

import streamlit as st

from api_client import BackendError, api_delete, api_get, api_post
from frontend.components.header import render_page_header
from data.sample_data import CUSTOMERS as SAMPLE_CUSTOMERS, MEMORIES


MEMORY_CATEGORIES = ["Preference", "Interaction", "Topic", "Interest", "Summary"]
CATEGORY_ICONS = {
    "Preference": "♡",
    "Interaction": "◷",
    "Topic": "⌁",
    "Interest": "✧",
    "Summary": "▤",
}


def _local_memories(customer_id: str, customer_name: str) -> list[dict]:
    if "demo_memories" not in st.session_state:
        st.session_state.demo_memories = [dict(memory) for memory in MEMORIES]
    memories = []
    for index, item in enumerate(st.session_state.demo_memories):
        if item.get("customer_id") == customer_id or item.get("customer") == customer_name:
            memories.append(
                {
                    **item,
                    "memory_id": item.get("id", f"sample-{customer_id}-{index}"),
                    "content": item.get("content", item.get("description", "")),
                    "created_at": item.get("date", "Sample data"),
                }
            )
    return memories


def _sample_interactions(customer_id: str) -> list[dict]:
    customer = SAMPLE_CUSTOMERS.get(customer_id, {})
    return [
        {
            "title": item["title"],
            "summary": item["summary"],
            "date": item["date"],
        }
        for item in customer.get("conversations", [])
    ]


def _backend_interactions(customer_id: str) -> list[dict]:
    result = api_get(f"/customers/{customer_id}/conversations")
    messages = result.get("messages", [])
    interactions = []
    seen = set()
    for message in reversed(messages):
        exchange_id = message["exchange_id"]
        if exchange_id in seen or message["role"] != "user":
            continue
        seen.add(exchange_id)
        interactions.append(
            {
                "title": message["message"][:90],
                "summary": message.get("summary", ""),
                "date": message["created_at"],
            }
        )
    return interactions[:3]


def render() -> None:
    render_page_header(
        "CUSTOMER CONTEXT",
        "Customer memory",
        "Preferences, topics and summaries saved for each customer.",
    )
    try:
        customers = api_get("/customers")
        backend_online = True
    except BackendError as exc:
        customers = [
            {"customer_id": key, **value, "preferences": value.get("tags", [])}
            for key, value in SAMPLE_CUSTOMERS.items()
        ]
        backend_online = False
        st.warning(f"{exc} Showing fictional sample memories; edits need the backend.")
    if not customers:
        st.info("No customer profiles are available yet.")
        return

    customer_map = {item["customer_id"]: item for item in customers}
    customer_ids = list(customer_map)
    preferred_customer = st.session_state.get("selected_customer", customer_ids[0])
    if st.session_state.get("memory_customer_id") not in customer_ids:
        st.session_state.memory_customer_id = (
            preferred_customer if preferred_customer in customer_ids else customer_ids[0]
        )
    selected_id = st.selectbox(
        "Select a customer",
        customer_ids,
        format_func=lambda value: f'{customer_map[value]["name"]} · {value}',
        key="memory_customer_id",
    )
    customer = customer_map[selected_id]
    customer_name = customer["name"]
    preferences = customer.get("preferences") or customer.get("tags") or []

    st.markdown(
        f'<div class="memory-customer-banner"><div class="memory-customer-avatar avatar-lilac">'
        f'{escape("".join(part[0] for part in customer_name.split()[:2]).upper())}</div>'
        f'<div class="memory-customer-identity"><span>SELECTED CUSTOMER</span>'
        f'<strong>{escape(customer_name)}</strong><small>Customer ID · {escape(selected_id)}'
        f' &nbsp; | &nbsp; {escape(customer.get("company", ""))}</small></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.expander("＋  Add a memory", expanded=False):
        with st.form("add_memory_form", clear_on_submit=True):
            title = st.text_input("Memory title", key="add_memory_title", max_chars=90)
            content = st.text_area(
                "Memory details",
                key="add_memory_description",
                max_chars=1000,
                height=90,
            )
            category = st.selectbox(
                "Memory category",
                MEMORY_CATEGORIES,
                key="add_memory_category",
            )
            submitted = st.form_submit_button("Add memory", type="primary")
        if submitted:
            if not title.strip() or not content.strip():
                st.warning("Add both a title and details before saving this memory.")
            elif backend_online:
                try:
                    api_post(
                        "/memories",
                        json={
                            "customer_id": selected_id,
                            "category": category,
                            "title": title.strip(),
                            "content": content.strip(),
                        },
                    )
                    st.success(f"Memory added to {customer_name}'s database record.")
                    st.rerun()
                except BackendError as exc:
                    st.error(f"Could not add memory: {exc}")
            else:
                st.session_state.memory_counter = st.session_state.get("memory_counter", 0) + 1
                st.session_state.demo_memories.append(
                    {
                        "id": f"local-{st.session_state.memory_counter}",
                        "customer_id": selected_id,
                        "customer": customer_name,
                        "category": category,
                        "title": title.strip(),
                        "description": content.strip(),
                        "confidence": "100",
                        "date": datetime.now().strftime("Added %b %d"),
                    }
                )
                st.success("Memory added for this session only; it is not persisted without the backend.")
                st.rerun()

    filter_col, category_col = st.columns([1.5, 1], gap="medium")
    with filter_col:
        search = st.text_input(
            "Search this customer's memories",
            placeholder="Search titles, notes, preferences…",
            key="memory_search",
        )
    with category_col:
        selected_category = st.selectbox(
            "Filter by category",
            ["All categories"] + MEMORY_CATEGORIES,
            key="memory_category_filter",
        )

    try:
        if backend_online:
            raw_memories = api_get(
                f"/customers/{selected_id}/memories",
                params={"q": search.strip()} if search.strip() else None,
            )
        else:
            raw_memories = _local_memories(selected_id, customer_name)
    except BackendError as exc:
        backend_online = False
        st.warning(f"{exc} Showing local sample memory data.")
        raw_memories = _local_memories(selected_id, customer_name)

    customer_memories = [
        {
            **item,
            "memory_id": item.get("memory_id", item.get("id", item.get("memory_id"))),
            "content": item.get("content", item.get("description", "")),
            "created_at": item.get("created_at", item.get("date", "")),
            "confidence": item.get("confidence", "100"),
        }
        for item in raw_memories
    ]
    if not backend_online and search.strip():
        term = search.lower()
        customer_memories = [
            item for item in customer_memories
            if term in f'{item["title"]} {item["content"]} {item["category"]}'.lower()
        ]
    if selected_category != "All categories":
        customer_memories = [
            item for item in customer_memories if item["category"] == selected_category
        ]

    preferences_memory = [
        item for item in customer_memories if item["category"] == "Preference"
    ]
    interactions = []
    try:
        interactions = (
            _backend_interactions(selected_id)
            if backend_online
            else _sample_interactions(selected_id)
        )
    except BackendError:
        interactions = _sample_interactions(selected_id)

    topics = sorted(
        {
            item["title"]
            for item in customer_memories
            if item["category"] in ("Topic", "Interest")
        }
    )
    details_col, history_col = st.columns([1, 1.35], gap="large")
    with details_col:
        st.markdown(
            '<div class="memory-detail-card"><div class="memory-detail-heading">CUSTOMER PREFERENCES</div>'
            + (
                "".join(
                    f'<div class="memory-preference"><span>♡</span><p>{escape(item["content"])}</p></div>'
                    for item in preferences_memory
                )
                if preferences_memory
                else '<p class="memory-empty-note">No preference memories saved for this customer yet.</p>'
            )
            + '<div class="memory-detail-heading memory-topic-heading">INTERESTS & FREQUENT TOPICS</div>'
            + '<div class="memory-tags">'
            + "".join(f"<span>{escape(str(tag))}</span>" for tag in preferences + topics)
            + "</div></div>",
            unsafe_allow_html=True,
        )
    with history_col:
        st.markdown(
            '<div class="memory-detail-card"><div class="memory-detail-heading">PREVIOUS INTERACTIONS</div>'
            + (
                "".join(
                    f'<div class="memory-interaction"><div><strong>{escape(item["title"])}</strong>'
                    f'<p>{escape(item["summary"])}</p></div>'
                    f'<span>{escape(item["date"])}</span></div>'
                    for item in interactions
                )
                if interactions
                else '<p class="memory-empty-note">No prior interactions are available.</p>'
            )
            + "</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="section-heading memory-section-heading"><div><h2>Saved memories</h2>'
        '<p>Search, filter, add or delete this customer’s database memories.</p></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="memory-summary"><div class="memory-summary-icon">◈</div><div>'
        f'<strong>{len(customer_memories)} memories shown</strong>'
        f'<span>{"Saved to SQLite" if backend_online else "Local sample data"}</span>'
        '</div><div class="memory-summary-mark">✦</div></div>',
        unsafe_allow_html=True,
    )
    if not customer_memories:
        st.info("No memories match those filters. Try another search or category.")
        return

    cards = st.columns(2, gap="medium")
    for index, item in enumerate(customer_memories):
        memory_id = item.get("memory_id")
        with cards[index % 2]:
            st.markdown(
                f'<div class="memory-card"><div class="memory-card-head">'
                f'<span class="memory-category"><i>{CATEGORY_ICONS.get(item["category"], "◈")}</i>'
                f'{escape(item["category"])}</span>'
                f'<span class="memory-confidence">{escape(str(item["confidence"]))}% match</span></div>'
                f'<h3>{escape(item["title"])}</h3><p>{escape(item["content"])}</p>'
                f'<div class="memory-card-foot"><span class="memory-customer">'
                f'{escape(customer_name)} · {escape(selected_id)}</span>'
                f'<span>{escape(str(item["created_at"]))}</span></div></div>',
                unsafe_allow_html=True,
            )
            if st.button(
                "Delete memory",
                key=f"delete_memory_{memory_id}",
                type="secondary",
                use_container_width=True,
            ):
                if backend_online:
                    try:
                        api_delete(f"/memories/{memory_id}")
                    except BackendError as exc:
                        st.error(f"Could not delete memory: {exc}")
                        continue
                else:
                    st.session_state.demo_memories = [
                        memory for memory in st.session_state.demo_memories
                        if memory.get("id") != memory_id
                    ]
                st.rerun()
