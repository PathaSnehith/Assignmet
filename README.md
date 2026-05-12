# Startup Hiring Intelligence Dashboard

## Project Overview

This project is a Data Engineering Intern assignment built to scrape remote developer job listings, clean the data, load it into a SQLite database, and expose the results through a FastAPI backend.

## What is included

- `scraper/fetch_jobs.py` — Scrapes job listings from RemoteOK and saves raw JSON to `data/raw/`
- `cleaning/clean_jobs.py` — Cleans raw JSON, normalizes text, removes duplicates, and writes cleaned CSV to `data/processed/`
- `database/load_data.py` — Loads cleaned data into `database/jobs.db` using SQLAlchemy and SQLite
- `api/main.py` — FastAPI backend to serve jobs and statistics

## Requirements

- Python 3.11+
- Dependencies in `requirements.txt`
- `data/raw/` and `data/processed/` directories
- `database/` directory for `jobs.db`

## Setup

1. Create or activate your virtual environment:

```bash
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the pipeline

1. Scrape raw jobs data:

```bash
python scraper/fetch_jobs.py
```

2. Clean the raw data:

```bash
python cleaning/clean_jobs.py
```

3. Load the cleaned data into SQLite:

```bash
python database/load_data.py
```

## Run the API

Start the FastAPI backend:

```bash
uvicorn api.main:app --reload
```

Open the API docs at:

- `http://127.0.0.1:8000/docs`

## API Endpoints

- `GET /` — Welcome message
- `GET /health` — API health status
- `GET /jobs` — Returns all jobs
- `GET /jobs?company=apollo` — Returns jobs filtered by company
- `GET /stats` — Returns stats: total_jobs, unique_companies, unique_locations

## Notes

- The scraper falls back to the RemoteOK API if HTML parsing cannot retrieve jobs.
- The cleaning step converts job skills to strings and removes duplicate rows.
- The database step replaces the `jobs` table each time it is run.

## GitHub Push

When you are ready to push to GitHub:

```bash
git add .
git commit -m "Add startup hiring intelligence pipeline and FastAPI backend"
git push origin main
```
