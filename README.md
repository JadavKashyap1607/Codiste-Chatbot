# Codiste - Chatbot

Simple FastAPI chatbot that supports:
- /chat endpoint (POST JSON { "message": "...", "session_id": "optional" })
- /healthz endpoint
- In-memory session state
- Fuzzy time parsing and clarifying questions
- Topic switch to mini knowledge base and resume
- Guardrails: gibberish, profanity, contradictory temperature

## Run locally

1. Create venv and install:
```bash
python -m venv venv
venv\Scripts\activate    # Windows
# or: source venv/bin/activate  (mac/linux)
pip install -r requirements.txt
uvicorn app.main:app --reload
