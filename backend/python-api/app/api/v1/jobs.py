from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from app.db.session import DatabaseUnavailable
from app.schemas.job import Job, JobFilters, JobPage
from app.schemas.match import Error
from app.services.jobs import search

router = APIRouter(responses={503: {"model": Error}})


def _list(filters: JobFilters, job_id: int | None = None) -> JobPage:
    try:
        return search(filters, job_id=job_id)
    except DatabaseUnavailable:
        raise HTTPException(503, "Job listings are temporarily unavailable.") from None


@router.get("/jobs")
def list_jobs(filters: Annotated[JobFilters, Query()]) -> JobPage:
    """Search published listings by title, location, either skill priority and work mode."""
    return _list(filters)


@router.get("/jobs/{id}", responses={404: {"model": Error}})
def get_job(id: Annotated[int, Path(ge=1, le=2**63 - 1)]) -> Job:
    """Return the public description and requirements of a published listing."""
    results = _list(JobFilters(page_size=1), job_id=id)
    if not results.items:
        raise HTTPException(404, "Job not found.")
    return results.items[0]
