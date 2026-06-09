# Game Ads AI Backend

FastAPI backend for the Game Ads AI material breakdown MVP.

## Current Scope

The backend currently includes:

- Project APIs and project default auto-processing settings.
- Image APIs, URL image records, local image upload, and static file serving.
- OCR MVP with `DummyOCRProvider`.
- AI material analysis with `DummyAnalysisProvider` and optional `OpenAIAnalysisProvider`.
- Prompt generation MVP.
- Tag management and dummy tag suggestions.
- Search/filter APIs.
- Single-image Markdown/JSON export.
- Image review status and favorite fields.
- Project stats.
- Project-level batch processing and selected-image batch processing.

It does not include real OCR, image generation, SAM, PSD export, S3, users, permissions, queues, task history, or deployment configuration.

## Install

```powershell
cd backend
py -m pip install -e ".[dev]"
```

## Configure

```powershell
copy .env.example .env
```

Default database URL:

```text
postgresql+psycopg://postgres:postgres@localhost:5432/game_ads_ai
```

Default analysis mode:

```env
ANALYSIS_PROVIDER=dummy
```

Optional OpenAI analysis mode:

```env
ANALYSIS_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

## Database

```powershell
createdb -U postgres game_ads_ai
py -m alembic upgrade head
py -m alembic current
```

If `createdb` is not available:

```powershell
psql -U postgres -c "CREATE DATABASE game_ads_ai;"
```

## Run

```powershell
py -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "service": "game-ads-ai-backend"
}
```

