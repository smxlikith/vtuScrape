# VTU Results Dashboard (React)

## Overview

This React app connects to the Flask backend APIs for authentication, scraping, and data views.

## Setup

1. Install dependencies.
2. Set `VITE_API_BASE_URL` if the backend runs on a different host/port.

## Environment

Create a local `.env` file based on `.env.example`:

- `VITE_API_BASE_URL` (default `http://localhost:5000`)

## Notes

- Sign in to unlock scrape, students, results, and subjects views.
- Batch scrape progress is polled every 3 seconds.
