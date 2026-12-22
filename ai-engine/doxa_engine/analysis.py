"""Orchestrate local extraction, optional user edits, coverage and projects."""

from .gap.compare import compare
from .parser import canonicalize, catalog, display_name, extract_job, extract_resume
from .recommendation import recommend


def effective(detected: list[str], override: list[str] | None) -> list[str]:
    """An empty override is a real edit. Only None means 'use detection'."""
    if override is None:
        return sorted(set(detected))
    return sorted({skill for item in override if (skill := canonicalize(item))})


def analyze(
    resume_text: str,
    job_text: str,
    *,
    candidate_skills: list[str] | None = None,
    required_skills: list[str] | None = None,
    preferred_skills: list[str] | None = None,
) -> dict:
    resume = extract_resume(resume_text)
    job = extract_job(job_text, include_guidance=False)
    candidate = effective(resume["skills"], candidate_skills)
    required = effective(job["required"], required_skills)
    preferred = effective(job["preferred"], preferred_skills)
    warnings = [*resume["warnings"], *job["warnings"]]
    if set(required) & set(preferred):
        preferred = sorted(set(preferred) - set(required))
        warnings.append("Skills in both job lists were counted once as required.")
    if not required:
        warnings.append(
            "There are no required skills to count. Add requirements to calculate coverage."
        )
    result = compare(required, candidate)
    names = dict(catalog())
    for skill in candidate + required + preferred:
        names.setdefault(skill, display_name(skill))

    return {
        **result,
        "candidate_skills": candidate,
        "required_skills": required,
        "preferred_skills": preferred,
        "detected": {
            "candidate_skills": resume["skills"],
            "required_skills": job["required"],
            "preferred_skills": job["preferred"],
        },
        "evidence": {"resume": resume["evidence"], "job": job["evidence"]},
        "display_names": names,
        "draft": job["draft"] and required_skills is None,
        "warnings": list(dict.fromkeys(warnings)),
        "recommendations": recommend(result["missing"], has_requirements=bool(required)),
    }
