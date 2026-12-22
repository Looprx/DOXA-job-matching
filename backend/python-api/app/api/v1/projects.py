from typing import Annotated

from doxa_engine.parser import canonicalize, catalog
from doxa_engine.recommendation import list_projects
from fastapi import APIRouter, Query

from app.schemas.match import ProjectList

router = APIRouter()


@router.get("/projects", response_model=ProjectList)
def get_projects(
    skill: Annotated[str | None, Query(min_length=1, max_length=80)] = None,
    page: Annotated[int, Query(ge=1, le=1000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 100,
) -> dict:
    """Browse the catalog by skill alias without sharing any text."""
    projects = list_projects()
    if skill:
        key = canonicalize(skill)
        projects = [p for p in projects if key in p["skills"]]
    start = (page - 1) * page_size
    return {
        "projects": projects[start : start + page_size],
        "display_names": catalog(),
        "total": len(projects),
        "page": page,
        "page_size": page_size,
    }
