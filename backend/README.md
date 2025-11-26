# VTUScrape Backend

## Overview

This backend exposes APIs for scraping VTU results and querying stored data. All data is now scoped per user, so every scrape and query is isolated behind authentication.

## Auth endpoints

- `POST /api/auth/register` → `{ "email", "password", "name" }`
- `POST /api/auth/login` → `{ "email", "password" }`
- `POST /api/auth/oauth/google` → `{ "access_token" | "id_token" | "code", "redirect_uri"? }`
- `POST /api/auth/oauth/github` → `{ "access_token" | "code", "redirect_uri"? }`
- `GET /api/auth/me` → `Authorization: Bearer <token>`

Attach the bearer token to every protected route in the `Authorization` header.

## Notes

- OAuth requests are verified on the backend using Google/GitHub APIs. The server supports either access tokens from the frontend or authorization codes from provider callbacks.
- Scraped HTML is stored under `storage/<user_id>/` for isolation.

## GPA endpoints

- `GET /api/gpa/sgpa/<usn>/<semester>` → returns SGPA once all subject credits are present
- `GET /api/gpa/cgpa/<usn>` → returns CGPA based on stored SGPA entries
- `POST /api/gpa/recalculate` → `{ "semester", "scheme_year" }`

Updating credits via `POST /api/subjects/credits` automatically recalculates SGPA/CGPA for the affected semester once all credits are available.

## Migrations

This backend uses Flask-Migrate. Set `FLASK_APP=backend.app:create_app` and run:

- `flask db init`
- `flask db migrate -m "add users and gpa tables"`
- `flask db upgrade`

If your `DATABASE_URL` points to a production database, set `AUTO_CREATE_DB=false` (and optionally point `DATABASE_URL` at a local SQLite database) before running migrations to prevent `db.create_all()` from executing during the CLI import.
