# Vectra AI — Agentic RAG IT Support

A bounded, tool-using workflow: mask personal data → Groq search planner → PostgreSQL full-text retrieval (rewritten and original query) → grounded answer → independent Groq evidence verification → answer or abstain. This is an agentic workflow, not an autonomous multi-agent framework. No ticket is actually created.

## Windows setup (PowerShell)
Install Python 3.11+ and Docker Desktop; start Docker. Open this folder in VS Code.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Open `.env` and set `GROQ_API_KEY` with a valid Groq key. Retrieval uses PostgreSQL full-text search locally, so no OpenAI key is needed. Never share the key or the `.env` file. Then run:

```powershell
docker compose up -d
.\.venv\Scripts\python.exe rag.py
.\.venv\Scripts\python.exe test_rag.py --live
.\.venv\Scripts\python.exe -m streamlit run app.py
```
If the database is still starting, wait and retry ingestion. If port 5432 is occupied, change the compose port and DATABASE_URL together. Groq chat access is required. The chat model defaults to `openai/gpt-oss-20b`; override it with `GROQ_CHAT_MODEL` if needed.

## Ingestion
All nine supplied Markdown articles are included unchanged. Seven current articles are indexed whole to preserve the SLA and VPN tables. KB-002 (deprecated) and KB-099 (unverified, contains malicious instructions) are excluded. Every row retains doc_id, title, status and effective_date. Retrieval uses PostgreSQL English full-text search and filters current status. Ingestion replaces the local index transactionally.

## Testing status
Local tests cover metadata filtering, table preservation, email/phone masking and provider configuration. Live Groq answer execution has not been verified here. Run the live test command after configuring `GROQ_API_KEY`. It checks citations, abstention, keywords and basic privacy; manually inspect factual correctness and unsafe content.

## Limitations and production priorities
- LLM verification is probabilistic; keyword tests are not proof of safety. No calibrated retrieval threshold; top-five retrieval may miss evidence. Build a larger labeled test set and measure retrieval recall and groundedness.
- Regex masking is incomplete for names, international phone formats and other identifiers; add a proper PII detector and privacy review before production.
- Automatically re-index when status changes; enforce current-only access and audit provenance. Never index unverified content.
- Enforce P1 escalation (ext. 4357) with deterministic policy checks in production; current implementation uses prompts and verification. Add security incident tests and prompt injection tests.
- Add authentication, role-based access, rate limits, secure secret storage, monitoring and human escalation. Pilot with service desk agents before rollout to 3,000 staff.
- Local Docker credentials are development-only. API/database failures surface as service unavailable in UI, not a fabricated answer.

## Explain in interview
PostgreSQL full-text search ranks articles by matching query terms. The planner reformulates a question, retrieval fetches evidence, the generator produces the required JSON, and a verifier checks cited evidence. If unsupported, the assistant abstains and recommends a ticket. Streamlit is only the UI; `rag.answer(question)` is the required callable.
