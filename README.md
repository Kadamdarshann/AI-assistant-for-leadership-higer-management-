# Domino's Internal AI Assistant

An internal management chatbot for querying customer and sales data using natural language.

This project is intentionally built without AI orchestration frameworks such as LangChain,
LangGraph, LlamaIndex, CrewAI, AutoGen, Haystack, or similar tools. The core chatbot flow is
implemented directly so the architecture is easy to explain in an interview.

## Module 0: Requirements Assumptions

Before implementation, the assignment ambiguities were resolved as follows:

- "Last quarter" means the most recently completed calendar quarter.
- "Lowest sale" means lowest total revenue, not lowest units sold.
- Products with zero recorded sales are excluded when asking for the lowest-selling purchased product.
- Mobile numbers are stored as normalized strings. Sample data treats mobile numbers as unique.

These decisions are recorded in `DECISION_LOG.md`.

## What This App Can Do

- Look up customer details by mobile number.
- Find the product with maximum sales during the last completed calendar quarter.
- Find the product with lowest revenue and the last customer who bought it.
- Keep simple per-session conversation history.
- Use safe, parameterized SQL for supported business queries.
- Optionally use Gemini for natural-language response polishing when `GEMINI_API_KEY` is set.
- Run through either a CLI or a simple local browser UI.

## Quick Start

For a very beginner-friendly guide, see `docs/BEGINNER_RUN_GUIDE.md`.

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open the VS Code terminal.
4. Install the project locally:

```powershell
python -m pip install -e .
```

5. Create the database:

```powershell
python -m dominos_ai.scripts.init_db
```

6. Start the chatbot:

```powershell
python -m dominos_ai.cli
```

To start the browser UI instead:

```powershell
python -m dominos_ai.web_ui
```

Then open:

```text
http://127.0.0.1:8000
```

7. Try these questions:

```text
Give me customer details for mobile number 9876543210.
Which product had the maximum sales during the last quarter?
Which product has the lowest sales, and who was the last customer who bought it?
```

## Optional Gemini Setup

The app works without Gemini for the supported assignment questions. To enable Gemini response
polishing, set an environment variable named `GEMINI_API_KEY` before running the CLI.

```powershell
$env:GEMINI_API_KEY="your-api-key-here"
python -m dominos_ai.cli
```

## Run Tests

```powershell
python -m unittest discover -s tests
```
