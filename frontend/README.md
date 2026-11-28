# Autonomous Content Studio — Frontend

The React and TypeScript single-page app for the seven-agent content-generation pipeline.
It sends product descriptions to the FastAPI backend at `/api/v1/pipeline/run`.
During local development, Vite proxies `/api` to `http://127.0.0.1:8000`.

## Run locally

Start the backend in a separate terminal first, then run:

```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1
```

Open http://127.0.0.1:5173.

## Scripts

| Command | Description |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run build` | Type-check and create the production bundle in `dist/` |
| `npm run lint` | Run Oxlint |
| `npm run preview` | Preview the production build |

For backend setup and Groq credentials, see [`../backend/README.md`](../backend/README.md).
