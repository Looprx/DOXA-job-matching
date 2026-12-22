"""Public job search. All user input is passed as bound values."""

from doxa_engine.parser import canonicalize

from app.db.session import read_only
from app.schemas.job import Job, JobFilters, JobPage


def _contains(value: str) -> str:
    """Treat LIKE wildcard characters typed by a student as literal text."""
    escaped = value.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    return f"%{escaped}%"


def _conditions(filters: JobFilters, job_id: int | None) -> tuple[str, dict[str, str | int]]:
    predicates = ["j.status = 'published'"]
    values: dict[str, str | int] = {}
    if job_id is not None:
        predicates.append("j.id = :job_id")
        values["job_id"] = job_id
    if filters.role:
        predicates.append("lower(j.title) LIKE lower(:role) ESCAPE '!'")
        values["role"] = _contains(filters.role)
    if filters.location:
        predicates.append("lower(j.location) LIKE lower(:location) ESCAPE '!'")
        values["location"] = _contains(filters.location)
    if filters.work_mode:
        predicates.append("j.work_mode = :work_mode")
        values["work_mode"] = filters.work_mode
    if filters.skill:
        # EXISTS filters jobs while keeping every skill for the matching job.
        predicates.append(
            "EXISTS (SELECT 1 FROM doxa.job_requirements r "
            "WHERE r.job_id = j.id AND r.skill_id = :skill)"
        )
        values["skill"] = canonicalize(filters.skill)
    return " AND ".join(predicates), values


def search(filters: JobFilters, *, job_id: int | None = None) -> JobPage:
    where, values = _conditions(filters, job_id)
    jobs: dict[int, Job] = {}
    with read_only() as connection:
        from sqlalchemy import text

        count = text(f"SELECT count(*) FROM doxa.jobs j WHERE {where}")
        total = connection.execute(count, values).scalar_one() if job_id is None else None
        # Page first. A join before LIMIT would split one vacancy across pages.
        page = text(f"""
            WITH selected AS (
                SELECT j.id, j.title, c.name AS company, j.description,
                       j.location, j.work_mode, j.published_at
                FROM doxa.jobs j
                JOIN doxa.companies c ON c.id = j.company_id
                WHERE {where}
                ORDER BY j.published_at DESC, j.id DESC
                LIMIT :limit OFFSET :offset
            )
            SELECT s.*, r.skill_id, r.priority
            FROM selected s
            LEFT JOIN doxa.job_requirements r ON r.job_id = s.id
            ORDER BY s.published_at DESC, s.id DESC, r.skill_id
        """)
        values.update(limit=filters.page_size, offset=(filters.page - 1) * filters.page_size)
        for row in connection.execute(page, values).mappings():
            key = row["id"]
            if key not in jobs:
                jobs[key] = Job.model_validate(row)
            if row["priority"] == "required":
                jobs[key].required_skills.append(row["skill_id"])
            elif row["priority"] == "preferred":
                jobs[key].preferred_skills.append(row["skill_id"])

    return JobPage(
        items=list(jobs.values()),
        total=len(jobs) if total is None else total,
        page=filters.page,
        page_size=filters.page_size,
    )
