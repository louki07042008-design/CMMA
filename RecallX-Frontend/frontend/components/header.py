from html import escape

import streamlit as st


def render_page_header(eyebrow: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="eyebrow">{escape(eyebrow)} '
        f'<span class="eyebrow-line"></span></div>'
        f'<h1>{escape(title)}</h1>'
        f'<p class="page-subtitle">{escape(subtitle)}</p>',
        unsafe_allow_html=True,
    )
