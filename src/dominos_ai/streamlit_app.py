"""Streamlit UI for Domino's Internal AI Assistant with modern Dark Theme & Domino's branding."""

from __future__ import annotations

import streamlit as st
from dominos_ai.cli import build_controller
from dominos_ai.config import load_settings


# Page Configuration
st.set_page_config(
    page_title="Domino's Internal AI Assistant",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Non-Invasive Domino's Dark Theme Styling
DOMINOS_CSS = """
<style>
    /* Custom Domino's Dark Header Banner */
    .dominos-banner {
        background: linear-gradient(135deg, #0B3C5D 0%, #001F3F 100%);
        padding: 18px 24px;
        border-radius: 12px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
        border: 1px solid #1E3A8A;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .dominos-title {
        font-size: 24px;
        font-weight: 700;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 12px;
        color: #FFFFFF;
    }
    .dominos-tag {
        background-color: #E31837;
        color: white;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .dominos-subtitle {
        font-size: 13px;
        color: #94A3B8;
        margin-top: 4px;
    }

    /* Metric Cards in Dark Sidebar */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        padding: 14px;
        border-radius: 8px;
        border: 1px solid #334155;
        margin-bottom: 12px;
    }
    .metric-title {
        font-size: 11px;
        font-weight: 700;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 16px;
        font-weight: 700;
        color: #38BDF8;
        margin-top: 4px;
    }
</style>
"""

st.markdown(DOMINOS_CSS, unsafe_allow_html=True)


def init_session_state() -> None:
    """Initialize conversation controller and message history."""
    if "controller" not in st.session_state:
        st.session_state.controller = build_controller()

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "👋 **Welcome to the Domino's Management Assistant.**\n\n"
                    "I can assist leadership & operations with:\n"
                    "- 👤 **Customer Profile & Lookup**\n"
                    "- 🍕 **Line-item Orders & Spending Breakdown**\n"
                    "- 🌟 **Star Products & Menu Performance**\n"
                    "- 📊 **Quarterly Sales Aggregation & Revenue Analysis**\n"
                    "- 💬 **Customer CSAT Ratings & Feedback Reviews**\n\n"
                    "Select a sample prompt from the sidebar or ask any management question below!"
                ),
            }
        ]


init_session_state()

# Header Banner
st.markdown(
    """
    <div class="dominos-banner">
        <div>
            <div class="dominos-title">
                🍕 Domino's Internal AI Assistant
                <span class="dominos-tag">Executive Ops</span>
            </div>
            <div class="dominos-subtitle">Natural Language Decision Intelligence for Leadership & Store Operations</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar UI
with st.sidebar:
    st.markdown("### 🏢 **Operations Hub**")

    settings = load_settings()
    db_exists = settings.database_path.exists()
    status_color = "🟢 Connected (SQLite)" if db_exists else "🔴 Database Missing"

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">Database Status</div>
            <div class="metric-value">{status_color}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("### 💡 **Quick Sample Queries**")

    sample_queries = [
        "🌟 What are our star products?",
        "👤 Look up customer details for customer ID 5.",
        "🍕 What did he order?",
        "📊 Which product had the maximum sales during the last quarter?",
        "📉 Which product has the lowest sales, and who was the last customer who bought it?",
        "💬 What is the customer feedback on Farmhouse Pizza?",
        "💬 Show feedback for Butterscotch Mousse Cake",
    ]

    selected_sample = None
    for q in sample_queries:
        if st.button(q, use_container_width=True):
            cleaned_q = q.split(" ", 1)[1] if q[0] in ("🌟", "👤", "🍕", "📊", "📉", "💬") else q
            selected_sample = cleaned_q

    st.markdown("---")
    if st.button("🔄 Reset Conversation Memory", use_container_width=True):
        st.session_state.controller = build_controller()
        st.session_state.messages = []
        st.rerun()

# Display existing chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Determine incoming user message
text_input = st.chat_input("Ask a management question...")
user_query = selected_sample or text_input

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.markdown(user_query)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing operational database..."):
            response = st.session_state.controller.handle_message(user_query)
            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()
