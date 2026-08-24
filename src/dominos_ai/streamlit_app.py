"""Streamlit UI for Domino's Internal AI Assistant with custom Domino's branding & CSS."""

from __future__ import annotations

import streamlit as st
from dominos_ai.cli import build_controller
from dominos_ai.config import load_settings
from dominos_ai.database import connect


# Page Configuration
st.set_page_config(
    page_title="Domino's Internal AI Assistant",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Domino's Theme CSS Injection
DOMINOS_CSS = """
<style>
    /* Main Background & Fonts */
    .stApp {
        background-color: #F8FAFC;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* Custom Domino's Header Banner */
    .dominos-banner {
        background: linear-gradient(135deg, #006491 0%, #004D70 100%);
        padding: 20px 24px;
        border-radius: 12px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .dominos-title {
        font-size: 26px;
        font-weight: 700;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .dominos-tag {
        background-color: #E31837;
        color: white;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .dominos-subtitle {
        font-size: 14px;
        color: #E2E8F0;
        margin-top: 4px;
    }

    /* KPI / Metric Cards in Sidebar */
    .metric-card {
        background: white;
        padding: 14px;
        border-radius: 8px;
        border: 1px solid #E2E8F0;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .metric-title {
        font-size: 12px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
    }
    .metric-value {
        font-size: 18px;
        font-weight: 700;
        color: #0F172A;
        margin-top: 2px;
    }

    /* Chat message bubble styling */
    .stChatMessage {
        border-radius: 10px;
        margin-bottom: 8px;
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
                    "I can assist you with:\n"
                    "- 👤 **Customer Lookups & Contact Details**\n"
                    "- 🍕 **Line-item Orders & Spending History**\n"
                    "- 🌟 **Star Products & Sales Rankings**\n"
                    "- 📊 **Quarterly Aggregations & Lowest Revenue Analysis**\n"
                    "- 💬 **Customer Feedback & Review Ratings**\n\n"
                    "Select a sample prompt from the sidebar or type a question below!"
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
            <div class="dominos-subtitle">Natural Language Decision Intelligence for Leadership & Store Management</div>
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
    status_color = "🟢 Connected" if db_exists else "🔴 Database Missing"
    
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
            # Clean emoji prefix for execution
            cleaned_q = q.split(" ", 1)[1] if q[0] in ("🌟", "👤", "🍕", "📊", "📉", "💬") else q
            selected_sample = cleaned_q

    st.markdown("---")
    if st.button("🔄 Reset Conversation Memory", use_container_width=True):
        st.session_state.controller = build_controller()
        st.session_state.messages = []
        st.rerun()

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


def handle_user_input(user_input: str) -> None:
    """Send user input to the assistant controller and render response."""
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing operational database..."):
            response = st.session_state.controller.handle_message(user_input)
            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})


# Process input from text box or sidebar button
if selected_sample:
    handle_user_input(selected_sample)

if prompt := st.chat_input("Ask a management question..."):
    handle_user_input(prompt)
