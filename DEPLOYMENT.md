# Deployment Guide

## Architecture

```
Browser → nginx:3000 ──/api/*──► backend:8000 (FastAPI/Uvicorn)
                   └──/*──► React SPA (static files)
```

The frontend container runs nginx, which:
- Serves the React SPA for all non-API routes
- Reverse-proxies `/api/*` and `/health` to the backend container

---

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GROQ_API_KEY` | For generation | — | Groq API key |
| `GROQ_API_KEY_1`–`GROQ_API_KEY_10` | No | — | Optional extra Groq keys, tried in order when rate limited |
| `APP_NAME` | No | `Autonomous Content Studio` | Application name |
| `APP_VERSION` | No | `0.1.0` | Application version |
| `LOG_LEVEL` | No | `INFO` | Uvicorn log level |
| `VITE_API_BASE_URL` | No | `` (empty) | Backend URL. Leave empty in Docker Compose; set for standalone deploys |
| `BACKEND_PORT` | No | `8000` | Host port mapped to the backend container |
| `FRONTEND_PORT` | No | `3000` | Host port mapped to the frontend container |

---

## Local Docker Deployment

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env and set GROQ_API_KEY
```

### 2. Build and start

```bash
docker compose up --build
```

### 3. Access

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Health check: http://localhost:8000/health

### Stop

```bash
docker compose down
```

---

## Production Deployment

### 1. Set environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```
GROQ_API_KEY=your-groq-api-key
VITE_API_BASE_URL=          # keep empty — nginx proxies /api to backend
FRONTEND_PORT=80
BACKEND_PORT=8000
LOG_LEVEL=WARNING
```

### 2. Build images

```bash
docker compose build
```

### 3. Start in detached mode

```bash
docker compose up -d
```

### 4. View logs

```bash
docker compose logs -f
```

### 5. Stop

```bash
docker compose down
```

---

## Standalone Backend (no Docker)

```bash
cd backend
pip install -r requirements.txt
export GROQ_API_KEY=your-groq-api-key
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Standalone Frontend (no Docker)

```bash
cd frontend
npm ci
VITE_API_BASE_URL=http://localhost:8000 npm run build
# Serve dist/ with any static file server
```

---

## Health Check

```
GET /health
```

Response:

```json
{"status": "healthy"}
```

Used by Docker Compose to gate frontend startup on backend readiness.

---

## Build Commands Reference

| Command | Description |
|---|---|
| `docker compose build` | Build both images |
| `docker compose build backend` | Build backend image only |
| `docker compose build frontend` | Build frontend image only |
| `docker compose up --build` | Build and start |
| `docker compose up -d` | Start detached |
| `docker compose down` | Stop and remove containers |
| `docker compose logs -f` | Tail logs |

---

## Troubleshooting

**Frontend shows "Network error — is the backend running?"**
- Confirm the backend container is healthy: `docker compose ps`
- Check backend logs: `docker compose logs backend`

**Backend exits immediately**
- The app starts without an API key, but generation requests require `GROQ_API_KEY` (or one of `GROQ_API_KEY_1`–`GROQ_API_KEY_10`). Check `docker compose logs backend`.

**Port already in use**
- Change `FRONTEND_PORT` or `BACKEND_PORT` in `.env`.

**Pipeline times out**
- The nginx `proxy_read_timeout` is set to 300 s. Long pipelines are expected; wait for completion.

**Changes to frontend code not reflected**
- Vite bakes `VITE_API_BASE_URL` at build time. Rebuild after changing it: `docker compose build frontend`.
