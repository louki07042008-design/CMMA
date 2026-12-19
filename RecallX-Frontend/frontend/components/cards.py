from html import escape

import streamlit as st


def render_metric_card(
    label: str,
    value: int | float | str,
    caption: str,
    color: str,
    icon: str,
    source: str,
) -> None:
    st.markdown(
        f'<div class="metric-card"><div class="metric-top">'
        f'<span class="metric-label">{escape(label)}</span>'
        f'<span class="metric-icon {escape(color)}">{escape(icon)}</span></div>'
        f'<div class="metric-value">{escape(str(value))}</div>'
        f'<div class="metric-foot"><span class="metric-delta {escape(color)}">'
        f'{escape(caption)}</span><span class="metric-period">{escape(source)}</span></div></div>',
        unsafe_allow_html=True,
    )
