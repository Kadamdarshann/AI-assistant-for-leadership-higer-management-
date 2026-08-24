# Domino's Internal AI Assistant

[![CI](https://github.com/Kadamdarshann/AI-assistant-for-leadership-higer-management-/actions/workflows/ci.yml/badge.svg)](https://github.com/Kadamdarshann/AI-assistant-for-leadership-higer-management-/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An internal management chatbot designed for leadership and operational teams to query customer and sales databases using natural language.

> **Zero Orchestration Frameworks**: This project is intentionally built completely from scratch without external AI orchestration frameworks (such as LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen, or Haystack). State management, conversational session memory, intent classification, and safe SQL execution are implemented directly for transparency and reliability.

---

## 🏛 Architecture Overview

```
User Input (CLI / Web UI)
         │
         ▼
┌─────────────────────────┐
│   Intent Classifier     │ ◄─── Context Carryover & Session Memory
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│ Safe Parameterized SQL  │
│       Generator         │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│    SQLite Database      │ (customer & sales relational tables)
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│   Response Generator    │ ───► (Optional Google Gemini API Polishing)
└──────────┬──────────────┘
           │
           ▼
Output to User (CLI / Web UI)
```

---

## 📋 Requirements & Domain Assumptions

All architectural and business decisions are documented in [`DECISION_LOG.md`](DECISION_LOG.md):
- **"Last Quarter"**: Resolved as the most recently completed calendar quarter (e.g., Q2 if current date is in Q3).
- **"Lowest Sale"**: Evaluated based on lowest total revenue generated.
- **Zero-Sales Exclusion**: Products with zero purchases on record are excluded when identifying the lowest-selling purchased product and its last buyer.
- **Data Normalization**: Mobile numbers and identifiers are normalized and indexed for fast, deterministic lookups.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10 or newer
- Git

### 2. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/Kadamdarshann/AI-assistant-for-leadership-higer-management-.git
cd AI-assistant-for-leadership-higer-management-
pip install -r requirements.txt
```

### 3. Initialize & Seed the Database
```bash
python -m dominos_ai.scripts.init_db
```

### 4. Run the Assistant

**Streamlit Dashboard Mode (Recommended):**
```bash
streamlit run streamlit_app.py
```

**Lightweight Built-in Browser UI (0 Dependencies):**
```bash
python -m dominos_ai.web_ui
```
Then navigate to `http://127.0.0.1:8000` in your web browser.

**Terminal CLI Mode:**
```bash
python -m dominos_ai.cli
```


---

## 💬 Sample Queries & Follow-ups

| Query Type | Example Natural Language Query |
|---|---|
| **Single-Table Customer Lookup** | `Give me customer details for mobile number 9876543210.` |
| **Order Items Lookup (with Follow-up)** | `What did he order?` / `What items did customer ID 5 purchase?` |
| **Star Products Intelligence** | `What are our star products?` / `What is our most bought product?` |
| **Quarterly Aggregation** | `Which product had the maximum sales during the last quarter?` |
| **Cross-Table JOIN** | `Which product has the lowest sales, and who was the last customer who bought it?` |
| **Customer Feedback & Ratings** | `What is the customer feedback on Farmhouse Pizza?` / `Show customer ratings for desserts` |
| **Conversational Memory Follow-up** | `Who was the last customer who bought it?` / `What is their email?` |


---

## ⚙️ Optional Gemini LLM Setup

The application works completely offline with built-in deterministic response templates. To enable optional LLM natural-language polishing:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Set your Google Gemini API key:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   # On Windows PowerShell:
   # $env:GEMINI_API_KEY="your-api-key-here"
   ```

---

## 🧪 Running Tests

Execute the unit test suite covering intent classification, date calculations, SQL safety, and multi-turn pipeline flows:

```bash
python -m unittest discover -s tests
```
or with pytest:
```bash
pytest
```

---

## 📄 License
This project is licensed under the [MIT License](LICENSE).
