from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Text = Annotated[str, StringConstraints(min_length=1, max_length=20_000)]
Skill = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
SkillList = Annotated[list[Skill], Field(max_length=200)]


class MatchRequest(BaseModel):
    """Omit a skill list to use detection. An empty array clears that list."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "resume_text": "Python, FastAPI, SQL",
                    "job_text": "Required: Python, SQL, Docker, Git",
                }
            ]
        },
    )
    resume_text: Text
    job_text: Text
    candidate_skills: SkillList | None = None
    required_skills: SkillList | None = None
    preferred_skills: SkillList | None = None

    @field_validator("resume_text", "job_text")
    @classmethod
    def nonblank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Enter text with at least one visible character.")
        return value


class SkillSets(BaseModel):
    candidate_skills: list[str]
    required_skills: list[str]
    preferred_skills: list[str]


class Evidence(BaseModel):
    resume: dict[str, str]
    job: dict[str, str]


class Project(BaseModel):
    id: str
    title: str
    skills: list[str]
    why: str
    difficulty: str
    hours: int
    prerequisites: list[str]
    steps: list[str]
    check: str
    question: str
    evidence: list[str]
    kind: Literal["project", "stretch", "unavailable"]


class ProjectList(BaseModel):
    total: int
    page: int
    page_size: int
    projects: list[Project]
    display_names: dict[str, str]


class MatchResponse(SkillSets):
    matched: list[str]
    missing: list[str]
    coverage_percent: float | None
    detected: SkillSets
    evidence: Evidence
    display_names: dict[str, str]
    draft: bool
    warnings: list[str]
    recommendations: list[Project]


class Error(BaseModel):
    detail: str
