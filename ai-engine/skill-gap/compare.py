"""Set comparison shared by the standalone example and the web app."""

from collections.abc import Iterable


def normalize(values: str | Iterable[str]) -> set[str]:
    """Accept a comma-separated string or an iterable of individual skills."""
    if isinstance(values, str):
        values = values.split(",")
    return {value.strip().casefold() for value in values if value.strip()}


def compare(required: str | Iterable[str], candidate: str | Iterable[str]) -> dict:
    """Return coverage of the distinct listed requirements only."""
    requirements = normalize(required)
    skills = normalize(candidate)
    matched = requirements & skills
    missing = requirements - skills
    return {
        "matched": sorted(matched),
        "missing": sorted(missing),
        "coverage_percent": round(100 * len(matched) / len(requirements), 1)
        if requirements
        else None,
    }
