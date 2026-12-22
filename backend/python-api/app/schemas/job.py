"""Public job properties only. Private recruiter and applicant records stay out."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

WorkMode = Literal["remote", "hybrid", "onsite"]
SearchText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=80, pattern=r"^[^\x00-\x1f]+$"
    ),
]


class JobFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: SearchText | None = None
    location: SearchText | None = None
    skill: SearchText | None = None
    work_mode: WorkMode | None = None
    page: int = Field(default=1, ge=1, le=1000)
    page_size: int = Field(default=10, ge=1, le=50)


class Job(BaseModel):
    id: int
    title: str
    company: str
    description: str
    location: str
    work_mode: WorkMode
    published_at: datetime
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)


class JobPage(BaseModel):
    items: list[Job]
    total: int
    page: int
    page_size: int
