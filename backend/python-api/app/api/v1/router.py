import os

from fastapi import APIRouter

from app.api.v1 import matches, projects, resumes
from app.schemas.match import Error

router = APIRouter(prefix="/api/v1", responses={413: {"model": Error}, 422: {"model": Error}})
router.include_router(matches.router, tags=["Comparison"])
router.include_router(projects.router, tags=["Projects"])
router.include_router(resumes.router, tags=["Résumés"])

# The matcher never opens a database. Enable public listings explicitly.
if os.getenv("DOXA_DATABASE_URL"):
    from app.api.v1 import jobs

    router.include_router(jobs.router, tags=["Published jobs"])

if os.getenv("DOXA_ACCOUNTS_URL"):
    from app.api.v1 import auth, candidate

    router.include_router(auth.router, tags=["Accounts"])
    router.include_router(candidate.router, tags=["Private records"])
