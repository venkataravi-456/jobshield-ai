# Deployment Guide

## Local Development (Windows)

```powershell
# Backend
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload

# Frontend (separate terminal)
streamlit run frontend/app.py --server.port 8501
```

## Docker Compose

```powershell
docker compose up --build
```
- FastAPI API: `http://localhost:8000`
- Streamlit UI: `http://localhost:8501`

## Security Checklist
- Copy `.env.example` to `.env`; never commit `.env` or Hugging Face tokens.
- Restrict `CORS_ORIGINS` to your deployed frontend domain.
- File uploads are restricted to `.txt`, `.md`, and `.pdf` with a `MAX_UPLOAD_MB` cap (default 2 MB) and parsed in-memory without writing uploads to disk.
- Analysis history is scoped by `X-Session-Id` header and redacts long digit runs and PAN-like strings.
- Do not expose SQLite `data/` directory publicly.
