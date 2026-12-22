"""One vocabulary for typed corrections and matching, with stable skill IDs."""

import json
import unicodedata
from importlib.resources import files

_SKILLS = json.loads(
    files("doxa_engine.data").joinpath("skill_aliases.json").read_text(encoding="utf-8")
)
_DASHES = str.maketrans("‐‑‒–—−", "------")


def clean(value: str) -> str:
    """Normalize Unicode, dashes and whitespace within a line, preserving case."""
    text = unicodedata.normalize("NFKC", value).translate(_DASHES)
    return " ".join(text.split())


def catalog() -> dict[str, str]:
    """Return a fresh lookup so a caller cannot change the shared vocabulary."""
    return {key: entry["name"] for key, entry in _SKILLS.items()}


ALIASES: dict[str, str] = {}
for skill_id, entry in _SKILLS.items():
    for alias in (skill_id, entry["name"], *entry.get("aliases", [])):
        key = clean(alias).casefold()
        if ALIASES.setdefault(key, skill_id) != skill_id:
            raise ValueError(f"Ambiguous alias in skill_aliases.json: {key}")


def canonicalize(value: str) -> str:
    """Allow a user to add a skill even if it isn't in our dictionary."""
    key = clean(value).casefold()
    return ALIASES.get(key, key)


def display_name(skill_id: str) -> str:
    key = canonicalize(skill_id)
    return _SKILLS[key]["name"] if key in _SKILLS else key
