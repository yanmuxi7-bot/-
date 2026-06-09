# Game Ads AI Frontend

Next.js frontend for the Game Ads AI material breakdown MVP.

## Current Scope

The frontend currently includes:

- Project list, creation, and detail pages.
- Project default auto-processing settings.
- Local image upload and URL image creation.
- Image list, preview, selectable cards, and single-image workbench.
- OCR, AI analysis, prompt generation, tag suggestion, and manual tag actions.
- Search and filters for text, tag, review status, and favorite.
- Project overview stats.
- Project-level batch processing and selected-image batch processing.
- Markdown/JSON export from the image workbench.

It does not include real OCR, image generation, SAM, PSD export, users, permissions, queues, or deployment configuration.

## Install

```powershell
cd frontend
npm install
copy .env.example .env.local
```

## Run

Start the backend first:

```powershell
cd ..\backend
py -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Then start the frontend:

```powershell
cd ..\frontend
npm run dev
```

Open:

```text
http://localhost:3000
```

## Check

```powershell
npm run typecheck
```

