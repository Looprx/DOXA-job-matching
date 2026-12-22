"""Map confirmed skill IDs to small projects. No résumé text needed."""

import json
from copy import deepcopy
from importlib.resources import files


def _load_catalog() -> tuple[list[dict], dict[str, dict], dict]:
    source = files("doxa_engine.data").joinpath("project_catalog.json")
    catalog = json.loads(source.read_text(encoding="utf-8"))
    by_skill = {}
    for project in catalog["projects"]:
        for skill in project["skills"]:
            if skill in by_skill:
                raise ValueError(f"More than one project assigned to {skill}")
            by_skill[skill] = project
    return catalog["projects"], by_skill, catalog["stretch"]


_PROJECTS, _BY_SKILL, _STRETCH = _load_catalog()


def list_projects() -> list[dict]:
    """List every catalog project with its complete set of supported skill IDs."""
    return deepcopy(_PROJECTS)


def _unavailable(skill: str, position: int) -> dict:
    """Keep an unknown gap visible without pretending to know how to teach it."""
    return {
        "id": f"unavailable-{position}",
        "kind": "unavailable",
        "skills": [skill],
        "title": "No catalog project yet",
        "why": (
            "This skill has no project in the local catalog. "
            "Check its spelling or keep it for manual planning."
        ),
        "difficulty": "",
        "hours": 0,
        "prerequisites": [],
        "steps": [],
        "check": "",
        "question": "",
        "evidence": [],
    }


def recommend(missing: list[str], *, has_requirements: bool) -> list[dict]:
    """Group related gaps, in first-seen order. Input is canonical skill IDs."""
    if not has_requirements:
        return []
    if not missing:
        return [deepcopy(_STRETCH)]

    plan = {}
    for position, skill in enumerate(dict.fromkeys(missing), start=1):
        project = _BY_SKILL.get(skill)
        if project is None:
            fallback = _unavailable(skill, position)
            plan[fallback["id"]] = fallback
            continue
        key = project["id"]
        if key not in plan:
            # Each response owns its lists. Show only gaps from this comparison.
            plan[key] = deepcopy(project)
            plan[key]["skills"] = []
        plan[key]["skills"].append(skill)
    return list(plan.values())
