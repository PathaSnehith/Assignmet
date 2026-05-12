from pathlib import Path
from typing import Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

app = FastAPI(
    title="Startup Hiring Intelligence Dashboard API",
    description="A simple backend API for job listings and analytics.",
    version="1.0.0",
)

DATABASE_PATH = Path(__file__).resolve().parents[1] / "database" / "jobs.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


def get_database_engine():
    """Create a SQLAlchemy engine for the SQLite database."""
    return create_engine(DATABASE_URL, echo=False, future=True)


def read_jobs_from_db(company_filter: Optional[str] = None) -> pd.DataFrame:
    """Read job records from the database, optionally filtering by company."""
    engine = get_database_engine()
    with engine.connect() as connection:
        query = "SELECT * FROM jobs"
        if company_filter:
            query += " WHERE LOWER(company) LIKE :company"
            params = {"company": f"%{company_filter.lower()}%"}
            df = pd.read_sql(query, connection, params=params)
        else:
            df = pd.read_sql(query, connection)
    return df


def compute_stats(df: pd.DataFrame) -> dict:
    """Compute simple statistics from the jobs DataFrame."""
    return {
        "total_jobs": int(df.shape[0]),
        "unique_companies": int(df["company"].nunique()) if "company" in df.columns else 0,
        "unique_locations": int(df["location"].nunique()) if "location" in df.columns else 0,
    }


@app.get("/", response_class=JSONResponse)
def read_root():
    """Root endpoint returning a welcome message."""
    print("GET / request received")
    return {"message": "Welcome to the Startup Hiring Intelligence Dashboard API."}


@app.get("/health", response_class=JSONResponse)
def health_check():
    """Health endpoint returning API status."""
    print("GET /health request received")
    return {"status": "ok", "detail": "API is running."}


@app.get("/jobs", response_class=JSONResponse)
def list_jobs(company: Optional[str] = Query(None, description="Filter jobs by company name")):
    """Return all jobs from the database, optionally filtered by company."""
    print(f"GET /jobs request received, company={company}")
    try:
        if not DATABASE_PATH.exists():
            raise FileNotFoundError(f"Database file not found: {DATABASE_PATH}")

        jobs_df = read_jobs_from_db(company_filter=company)
        jobs = jobs_df.to_dict(orient="records")
        return {"count": len(jobs), "jobs": jobs}
    except FileNotFoundError as error:
        print(f"Database file error: {error}")
        raise HTTPException(status_code=500, detail=str(error))
    except SQLAlchemyError as error:
        print(f"Database error: {error}")
        raise HTTPException(status_code=500, detail="Failed to query jobs from the database.")
    except Exception as error:
        print(f"Unexpected error: {error}")
        raise HTTPException(status_code=500, detail="Unexpected server error.")


@app.get("/stats", response_class=JSONResponse)
def stats():
    """Return basic job statistics from the database."""
    print("GET /stats request received")
    try:
        if not DATABASE_PATH.exists():
            raise FileNotFoundError(f"Database file not found: {DATABASE_PATH}")

        jobs_df = read_jobs_from_db()
        stats_data = compute_stats(jobs_df)
        return stats_data
    except FileNotFoundError as error:
        print(f"Database file error: {error}")
        raise HTTPException(status_code=500, detail=str(error))
    except SQLAlchemyError as error:
        print(f"Database error: {error}")
        raise HTTPException(status_code=500, detail="Failed to compute stats from the database.")
    except Exception as error:
        print(f"Unexpected error: {error}")
        raise HTTPException(status_code=500, detail="Unexpected server error.")
