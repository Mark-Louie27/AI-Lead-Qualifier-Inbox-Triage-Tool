"""
AI Inbox Triage & Lead Qualifier — Streamlit Dashboard

Run with:  streamlit run streamlit_app.py

A Virtual Assistant pastes a raw email, clicks "Analyze", and gets:
  - Category + priority badges
  - Extracted structured JSON (sender, intent, action items, budget, urgency)
  - A ready-to-send draft reply
  - A running table of everything processed this session
"""

from __future__ import annotations

import json
import os

import streamlit as st
from dotenv import load_dotenv

from backend.models import Priority, TriageResult
from backend.triage_engine import TriageProcessingError, process_email

load_dotenv()

st.set_page_config(
    page_title="AI Inbox Triage & Lead Qualifier",
    page_icon="📥",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history: list[TriageResult] = []

# ---------------------------------------------------------------------------
# Sidebar — API key + quick stats
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("📥 Inbox Triage")
    st.caption("AI-powered email triage for Virtual Assistants")

    env_key_present = bool(os.environ.get("ANTHROPIC_API_KEY"))
    if not env_key_present:
        key_input = st.text_input(
            "Anthropic API Key",
            type="password",
            help="Or set ANTHROPIC_API_KEY in your .env file to skip this.",
        )
        if key_input:
            os.environ["ANTHROPIC_API_KEY"] = key_input
    else:
        st.success("API key loaded from environment ✔")

    st.divider()
    st.metric("Emails processed", len(st.session_state.history))
    high_priority = sum(
        1
        for r in st.session_state.history
        if r.extraction.priority == Priority.HIGH
    )
    st.metric("High priority", high_priority)

    if st.session_state.history and st.button("Clear history", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# ---------------------------------------------------------------------------
# Main — input
# ---------------------------------------------------------------------------
st.header("Paste an email to triage")

raw_email = st.text_area(
    "Raw email text",
    height=200,
    placeholder=(
        "From: jane@clientco.com\n"
        "Subject: Need this fixed ASAP\n\n"
        "Hi, our checkout page has been down since this morning and we're "
        "losing sales. Can someone look at this today?\n\nThanks,\nJane"
    ),
)

col1, col2 = st.columns([1, 5])
with col1:
    analyze_clicked = st.button("🔍 Analyze Email", type="primary")

if analyze_clicked:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        st.error("Please enter your Anthropic API key in the sidebar first.")
    else:
        with st.spinner("Claude is triaging this email..."):
            try:
                result = process_email(raw_email)
                st.session_state.history.insert(0, result)
                st.success("Email triaged successfully.")
            except TriageProcessingError as exc:
                st.error(str(exc))

st.divider()

# ---------------------------------------------------------------------------
# Badge helpers
# ---------------------------------------------------------------------------
PRIORITY_COLORS = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
CATEGORY_COLORS = {
    "Urgent Client Issue": "🚨",
    "Potential Sales Lead": "💰",
    "General Inquiry": "💬",
    "Spam/Newsletter": "🗑️",
}

# ---------------------------------------------------------------------------
# View toggle
# ---------------------------------------------------------------------------
if st.session_state.history:
    view_mode = st.radio(
        "View", ["Card View", "Table View"], horizontal=True, label_visibility="collapsed"
    )

    if view_mode == "Table View":
        import pandas as pd

        df = pd.DataFrame([r.to_summary_dict() for r in st.session_state.history])
        st.dataframe(df, use_container_width=True, hide_index=True)

    else:
        for result in st.session_state.history:
            e = result.extraction
            with st.container(border=True):
                header_col, badge_col = st.columns([3, 2])
                with header_col:
                    st.subheader(e.sender_name)
                    st.caption(result.processed_at.strftime("%b %d, %Y %H:%M UTC"))
                with badge_col:
                    st.markdown(
                        f"{CATEGORY_COLORS.get(e.category.value, '')} **{e.category.value}**"
                        f"&nbsp;&nbsp;|&nbsp;&nbsp;"
                        f"{PRIORITY_COLORS.get(e.priority.value, '')} **{e.priority.value} Priority**"
                    )

                st.markdown(f"**Intent:** {e.intent}")

                meta_col1, meta_col2 = st.columns(2)
                with meta_col1:
                    st.markdown(f"**Urgency:** {e.urgency_level.value}")
                with meta_col2:
                    st.markdown(f"**Budget:** {e.budget or 'Not mentioned'}")

                if e.key_action_items:
                    st.markdown("**Action Items:**")
                    for item in e.key_action_items:
                        st.markdown(f"- {item}")

                tab_reply, tab_json = st.tabs(["✉️ Draft Reply", "🧾 Extracted JSON"])

                with tab_reply:
                    if e.draft_reply:
                        st.code(e.draft_reply, language=None, wrap_lines=True)
                    else:
                        st.caption("No reply drafted (spam/newsletter).")

                with tab_json:
                    st.code(
                        json.dumps(result.model_dump(mode="json"), indent=2),
                        language="json",
                    )

                with st.expander("Original email"):
                    st.text(result.raw_email)
else:
    st.info("No emails processed yet. Paste one above and click **Analyze Email**.")
