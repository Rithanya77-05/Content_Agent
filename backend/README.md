# Autonomous Content Studio — Backend

A FastAPI backend for a seven-agent AI system that transforms a product description into a complete marketing package.

---

## Project Architecture

```
backend/
├── app/
│   ├── api/
│   │   ├── routes/         # One file per feature domain
│   │   └── router.py       # Master router — aggregates all route files
│   ├── core/
│   │   ├── config.py       # Centralized settings via Pydantic Settings
│   │   ├── logging.py      # Reusable logger factory
│   │   ├── exceptions.py   # Global exception handlers
│   │   └── constants.py    # App-wide constants
│   ├── agents/             # Agent framework, prompts, schemas, and seven agents
│   ├── services/           # Groq client, key rotation, and shared services
│   └── main.py             # App factory and entry point
├── tests/                  # Pytest test suite
├── .env.example            # Environment variable template
├── requirements.txt
└── .gitignore
```

---

## Folder Responsibilities

| Folder | Responsibility |
|---|---|
| `api/routes/` | One route file per domain (system, content, agents, etc.) |
| `api/router.py` | Single place that registers all routers into the app |
| `core/` | Infrastructure concerns: config, logging, error handling |
| `agents/` | Specialized content-generation agents and shared execution framework |
| `services/` | Shared integrations: Groq chat completions and rate-limit-aware key rotation |
| `tests/` | All test files mirroring the app structure |

---

## Installation

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
copy .env.example .env
```

---

## Running the Server

```bash
uvicorn app.main:app --reload
```

Server runs at: http://127.0.0.1:8000

Interactive docs: http://127.0.0.1:8000/docs

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Application display name | `Autonomous Content Studio` |
| `APP_VERSION` | Current version | `0.1.0` |
| `LOG_LEVEL` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `INFO` |
| `GROQ_API_KEY` | Groq API key | — |
| `GROQ_API_KEY_1`–`GROQ_API_KEY_10` | Optional additional keys for automatic rotation on rate limits | — |

Set at least one Groq key in `backend/.env` before running content-generation requests.

---

## Running Tests

```bash
pytest tests/
```
