# Prompt Log

This file records implementation prompts in chronological order. Each prompt is appended verbatim when it is generated.

---

## Module 0: Requirements clarification & assumption log

```text
You are helping build a production-quality AI-powered internal management chatbot for a Domino's-like company. This is a real AI Engineering take-home assignment, so the work must be incremental, explainable, and interview-ready.

For this task, implement only Module 0: requirements clarification and assumption logging. Do not build the chatbot, database, LLM client, SQL pipeline, UI, or any later module yet.

Create a lightweight project documentation foundation that captures the key product and engineering assumptions before implementation begins.

Requirements:

1. Create or update a `DECISION_LOG.md` file with a Module 0 entry that documents the following decisions:
   - Interpret "last quarter" as the most recently completed calendar quarter, not the trailing 90 days.
   - Interpret "lowest sale" as the lowest total revenue, not lowest units sold.
   - Exclude products with zero recorded sales when asking for the lowest-selling purchased product; if no purchases exist, return a clear "no purchases on record" style response.
   - Store mobile numbers as normalized strings and treat uniqueness as a business assumption for sample data, while avoiding overcomplicated phone validation in this module.

2. For each decision, include:
   - The ambiguity or requirement being resolved.
   - Alternatives considered.
   - The selected decision.
   - Why the decision is reasonable for this assignment.
   - Any risk or future improvement.

3. Create or update a short `README.md` section titled "Module 0: Requirements Assumptions" that summarizes these assumptions in plain English for an interviewer or reviewer.

4. Keep the content concise, professional, and honest. This should read like a real engineering decision record, not a polished retrospective written after the fact.

5. Do not introduce external AI orchestration frameworks such as LangChain, LangGraph, LlamaIndex, CrewAI, AutoGen, Haystack, or similar tools.

6. Do not add code yet unless it is strictly necessary for documentation generation. Prefer simple Markdown files for this module.

Acceptance criteria:

- `DECISION_LOG.md` exists and contains a clear Module 0 entry.
- `README.md` exists or is updated with a concise Module 0 assumptions section.
- The decisions are explicit enough that later modules can consistently implement date handling, sales aggregation, zero-sale product behavior, and mobile number handling.
- No later module work is implemented.
```
