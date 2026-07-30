# Autonomous Content Studio — Backend

A production-ready FastAPI backend foundation for a multi-agent AI system that transforms a product update into a complete marketing package.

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
│   ├── agents/             # AI agents (Phase 2+)
│   ├── services/           # Business logic and orchestration
│   ├── schemas/            # Pydantic request/response models
│   ├── utils/              # Shared utility functions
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
| `agents/` | Specialized AI agents (Phase 2) |
| `services/` | Orchestration and business logic between agents |
| `schemas/` | Pydantic models for all API inputs and outputs |
| `utils/` | Pure helper functions with no business logic |
| `tests/` | All test files mirroring the app structure |

---

## Installation

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
cp .env.example .env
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
| `OPENAI_API_KEY` | OpenAI API key (used in Phase 2) | — |

---

## Running Tests

```bash
pytest tests/
```
