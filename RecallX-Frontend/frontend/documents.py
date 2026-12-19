from html import escape

import streamlit as st

from api_client import BackendError, api_delete, api_get, api_post
from frontend.components.header import render_page_header


def render() -> None:
    render_page_header(
        "KNOWLEDGE LIBRARY",
        "Document library",
        "Upload fictional customer notes and search their extracted text.",
    )
    st.info("Documents are processed and stored by the local RecallX API. TXT, CSV and text-readable PDF files are supported (5 MB maximum).")

    try:
        customers = api_get("/customers")
    except BackendError as exc:
        st.error(str(exc))
        st.caption("Start the backend to upload, search, preview, or delete stored documents.")
        return

    customer_options = ["Unassigned"] + [
        item["customer_id"] for item in customers
    ]
    customer_id = st.selectbox(
        "Associate upload with a customer",
        customer_options,
        format_func=lambda value: (
            "Unassigned" if value == "Unassigned"
            else f'{next((item["name"] for item in customers if item["customer_id"] == value), value)} · {value}'
        ),
        key="document_customer_id",
    )
    uploaded_file = st.file_uploader(
        "Choose a TXT, CSV, or PDF document",
        type=["txt", "csv", "pdf"],
        key="document_upload",
        help="Maximum file size: 5 MB. Customer IDs in labeled sample notes are matched automatically when unassigned.",
    )
    if st.button(
        "Upload and process document",
        type="primary",
        disabled=uploaded_file is None,
        key="upload_document",
    ):
        try:
            response = api_post(
                "/documents/upload",
                data={} if customer_id == "Unassigned" else {"customer_id": customer_id},
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "application/octet-stream",
                    )
                },
            )
            if response.get("duplicate"):
                st.warning("This document is already in the library; the existing record was kept.")
            else:
                st.success(f"Processed and stored {response['filename']}.")
            st.rerun()
        except BackendError as exc:
            st.error(f"Could not process this document: {exc}")

    search_col, refresh_col = st.columns([4, 1])
    with search_col:
        search = st.text_input(
            "Search document content",
            placeholder="Search extracted text…",
            key="document_search",
        )
    with refresh_col:
        st.write("")
        refresh = st.button("Refresh", key="refresh_documents")

    try:
        if search.strip():
            documents = api_get("/documents/search", params={"q": search.strip()})
        else:
            documents = api_get("/documents")
    except BackendError as exc:
        st.error(f"Could not load documents: {exc}")
        return

    st.markdown(
        f'<div class="memory-summary"><div class="memory-summary-icon">▤</div><div>'
        f'<strong>{len(documents)} document{"s" if len(documents) != 1 else ""} found</strong>'
        '<span>Saved in the local SQLite database</span></div></div>',
        unsafe_allow_html=True,
    )
    if not documents:
        st.info("No documents match this search. Upload a sample document or try a different term.")
        return

    for document in documents:
        document_id = document["document_id"]
        customer_label = document.get("customer_id") or "Unassigned"
        size_kb = max(1, round(document.get("size_bytes", 0) / 1024))
        with st.expander(
            f'{document["filename"]} · {customer_label} · {size_kb} KB',
            expanded=False,
        ):
            try:
                detail = api_get(f"/documents/{document_id}")
                excerpt = document.get("excerpt")
                if excerpt:
                    st.caption(f"Search excerpt: {excerpt}")
                st.markdown(
                    f'<div class="document-preview">{escape(detail["extracted_text"])}</div>',
                    unsafe_allow_html=True,
                )
                st.caption(
                    f'{document["content_type"]} · Added {document["created_at"]}'
                )
                confirm_key = f"confirm_delete_document_{document_id}"
                st.checkbox(
                    "Confirm document deletion",
                    key=confirm_key,
                )
                if st.button(
                    "Delete document",
                    key=f"delete_document_{document_id}",
                    disabled=not st.session_state.get(confirm_key, False),
                ):
                    api_delete(f"/documents/{document_id}")
                    st.success("Document deleted.")
                    st.rerun()
            except BackendError as exc:
                st.error(f"Could not load this document: {exc}")
