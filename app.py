
"""HTTP API for the fictional job feed."""

from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search


# Create FastAPI application
app = FastAPI(
    title="Pehla Kadam Job Feed API",
    description="Search fictional fresher job listings.",
    version="1.0.0",
)


# Load the original job dataset
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "jobs.json"

JOBS = load(DATA_FILE)


@app.get("/")
def home():
    return {
        "message": "Welcome to the Pehla Kadam Job Feed API",
        "status": "running",
        "total_jobs": len(JOBS)
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None),
    q: str | None = Query(default=None)
):
    results = search(
        JOBS,
        city=city,
        role_contains=q,
        fresher_only=True
    )

    return results