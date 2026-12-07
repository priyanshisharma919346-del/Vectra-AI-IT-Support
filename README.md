# Vectra AI — Agentic RAG IT Support

A bounded, tool-using workflow: mask personal data → Groq search planner → local BM25 retrieval from the bundled knowledge base (rewritten and original query) → grounded answer → independent Groq evidence verification → answer or abstain. This is an agentic workflow, not an autonomous multi-agent framework. No ticket is actually created.

## Local setup (PowerShell)
Install Python 3.11+. Open this folder in VS Code.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Open `.env` and set `GROQ_API_KEY` with a valid Groq key. The bundled Markdown files are searched locally, so no database or OpenAI key is needed. Never share the key or the `.env` file. Run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from this repository, branch `main`, and entrypoint `app.py`.
3. In **Advanced settings → Secrets**, add:

```toml
GROQ_API_KEY = "your-new-groq-key"
```

The app reads the key from Streamlit Secrets; do not commit it to GitHub. No hosted database is required. The model defaults to `openai/gpt-oss-20b`; override `GROQ_CHAT_MODEL` locally or in app secrets if needed.

## Knowledge base and testing
All nine supplied Markdown articles are included unchanged. Seven current articles are searched; KB-002 (deprecated) and KB-099 (unverified, contains malicious instructions) are excluded. Local BM25 retrieval ranks matching terms without a database. Run `.\.venv\Scripts\python.exe -m unittest -v` for local tests and `.\.venv\Scripts\python.exe test_rag.py --live` after configuring Groq to check citations, abstention, expected keywords and basic privacy.

## Limitations and production priorities
- LLM verification is probabilistic; keyword tests are not proof of safety. No calibrated retrieval threshold; top-five retrieval may miss evidence. Build a larger labeled test set and measure retrieval recall and groundedness.
- Regex masking is incomplete for names, international phone formats and other identifiers; add a proper PII detector and privacy review before production.
- Automatically re-index when status changes; enforce current-only access and audit provenance. Never index unverified content.
- Enforce P1 escalation (ext. 4357) with deterministic policy checks in production; current implementation uses prompts and verification. Add security incident tests and prompt injection tests.
- Add authentication, role-based access, rate limits, secure secret storage, monitoring and human escalation. Pilot with service desk agents before rollout to 3,000 staff.
- Local Docker credentials are development-only. API/database failures surface as service unavailable in UI, not a fabricated answer.

## Explain in interview
Local BM25 ranks current knowledge-base articles by matching query terms. The planner reformulates a question, retrieval fetches evidence, the generator produces the required JSON, and a verifier checks cited evidence. If unsupported, the assistant abstains and recommends a ticket. Streamlit is only the UI; `rag.answer(question)` is the required callable.
