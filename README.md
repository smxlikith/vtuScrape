# vtuScrape

VTU results scraping and analytics platform with a Flask + Celery backend and a React (Vite) dashboard frontend. It supports authenticated scraping, batch processing, and result querying for VTU students.

## What it does

- Scrape VTU results for a single student or an entire batch.
- Store and query results by student, batch, semester, or subject.
- Track scrape task progress and handle long‑running batch jobs.
- Manage subject credits and GPA calculations (SGPA/CGPA).

### Backend

- **Python / Flask** — REST APIs
- **SQLAlchemy + Flask-Migrate** — data layer & migrations
- **Celery + Redis** — async batch scrape tasks
- **Marshmallow** — validation

### Frontend

- **React + Vite** — SPA dashboard
- **Tailwind CSS** — UI styling
- **React Router** — routing

## Project structure

```
backend/           # Flask API, Celery worker, scraper logic
frontend/          # React dashboard UI
storage/           # Scraped HTML storage (per-user in backend)
instance/          # Local instance configs (if any)
```

## Authentication & data isolation

All API routes (except auth) require a bearer token in `Authorization`. Scraped HTML and database records are scoped to the authenticated user, so each user only sees their own data.

## Core API surface (high-level)

- **Auth**: register, login, oauth
- **Scrape**: single student scrape, batch scrape, task status
- **Results**: by student, batch+semester, batch+subject
- **Students / Batches / Branches**: list and lookup helpers
- **Subjects**: update subject credits and list uncredited subjects
- **GPA**: SGPA/CGPA calculations

Refer to `backend/README.md` for detailed endpoint docs.

## Getting started

### Backend

1. Install Python deps from `backend/requirements.txt`.
2. Configure environment variables (see `backend/.env` if present).
3. Run the Flask server and Celery worker.

### Frontend

1. Install deps from `frontend/package.json`.
2. Set `VITE_API_BASE_URL` if backend isn’t on `http://localhost:5000`.
3. Start Vite dev server.

## Data flow (high level)

1. User logs in and receives JWT.
2. Frontend calls scrape APIs with token.
3. Results stored and indexed per user.
4. UI fetches results, students, and GPA data via API.

## Notes

- Batch scraping runs in the background via Celery and can be monitored via task status.
- Subject credits are required for SGPA/CGPA calculations.
