"""Deterministic dictionary matching with short-lived, local evidence."""

import re
from collections.abc import Iterable

from .normalize import ALIASES, clean

# Try longer names first. A normal word boundary would split C++ and C#.
_NAMES = "|".join(re.escape(name) for name in sorted(ALIASES, key=len, reverse=True))
_SKILL = re.compile(rf"(?<![\w+#.@])(?=[a-z.])(?:{_NAMES})(?![\w+#@])", re.IGNORECASE)
_CONTACT = re.compile(r"(?:^| )(?:(?:https?://|www\.)\S+|\S+@\S+)", re.IGNORECASE)
_CONTEXT = re.compile(
    r"(?:\b(?:in|using|use|used|know|with|learned|and|or|include|including|need)|[:/(&])$",
    re.IGNORECASE,
)
_LANGUAGE = re.compile(
    r" (?:developer|language|programming|skills?|engineer|and|or|is|are)\b", re.IGNORECASE
)


_NEGATION = re.compile(
    r"\b(?:no (?:experience|knowledge) (?:in|with|of)|not familiar with|never used|without|not) $",
    re.IGNORECASE,
)
_NOT_REQUIRED = re.compile(r" (?:is |are )?not (?:required|mandatory)\b", re.IGNORECASE)


def _ambiguous(match: re.Match[str]) -> bool:
    """Accept short language names in lists and programming contexts."""
    word = match[0]
    before = match.string[max(0, match.start() - 32) : match.start()]
    after = match.string[match.end() : match.end() + 32]
    if _NEGATION.search(before) or _NOT_REQUIRED.match(after):
        return True
    if word.casefold() not in {"c", "r", "go", "rest"}:
        return False
    if not before.strip(" -*•") and not after.strip(" .()"):
        return False
    if word == "REST":
        return False
    if before.rstrip().endswith("/") or after.lstrip().startswith("/"):
        return False
    if word.islower() or after.startswith(("&", ":", "-")):
        return True
    return not (_CONTEXT.search(before.rstrip()) or _LANGUAGE.match(after))


def _snippet(line: str, start: int, stop: int) -> str:
    """Keep the actual occurrence visible, even near the end of a long line."""
    left, right = max(0, start - 40), min(len(line), stop + 40)
    return ("…" if left else "") + line[left:right] + ("…" if right < len(line) else "")


def _lines(text: str) -> Iterable[str]:
    for raw in text.splitlines():
        line = _CONTACT.sub(" ", clean(raw)).strip()
        if line:
            yield line


def _detect(
    lines: Iterable[str], description: str, *, explicit: bool = False
) -> tuple[dict[str, str], list[str]]:
    evidence = {}
    warnings = []
    skipped = unknown = False
    for line in lines:
        # Keep offsets relative to the full line so snippets can show adjacent terms.
        for part in re.finditer(r"[^,;|•]+", line):
            item = part[0]
            found = False
            for match in _SKILL.finditer(item):
                key = match[0].casefold()
                if key not in ALIASES or _ambiguous(match):
                    skipped = True
                    continue
                found = True
                skill = ALIASES[key]
                if skill not in evidence:
                    start = part.start() + match.start()
                    evidence[skill] = _snippet(line, start, start + len(match[0]))
            # Flag likely list entries only. Unknown words in prose may be names.
            listed = explicit or len(item) != len(line) or line.startswith(("- ", "* "))
            if listed and not found and any(ch.isalpha() for ch in item):
                unknown = True
    if skipped:
        warnings.append(
            f"An ambiguous term in {description} was skipped. Check the skill list."
        )
    if unknown:
        warnings.append(
            f"Some list items in {description} were not recognized. Add any missing skills."
        )
    return evidence, warnings


def extract_resume(text: str) -> dict:
    evidence, warnings = _detect(_lines(text), "your résumé")
    if not evidence:
        warnings.append(
            "No skills from the dictionary were found in your résumé. Add skills manually."
        )
    return {"skills": sorted(evidence), "evidence": evidence, "warnings": warnings}


_REQUIRED = (
    r"required|requirements?|skills required|mandatory|must[ -]haves?|essential"
    r"|(?:minimum|basic) (?:qualifications|requirements)"
)
_PREFERRED = (
    r"preferred|skills preferred|preferences?|optional|desirable"
    r"|(?:nice|good)[ -]to[ -]haves?|bonus"
)
_NEXT = r"benefits|responsibilities|about (?:us|the (?:job|role|company))|how to apply|perks"
_HEADING = re.compile(
    rf"(?<!\w)(?:(?P<required>{_REQUIRED})|(?P<preferred>{_PREFERRED})|(?P<other>{_NEXT}))"
    r"(?: (?:technical )?(?:skills?|qualifications?|requirements?|experience|technologies))?"
    r"(?:\*\*)?(?: *[:-] *|(?= |$))",
    re.IGNORECASE,
)
_SUFFIX = re.compile(
    r" \(?(?P<label>required|mandatory|preferred|optional)\)?[.!]?(?=,|$)", re.IGNORECASE
)


def _append(groups: dict[str, list[str]], section: str, chunk: str) -> None:
    """An explicit local label like 'Docker (preferred)' overrides the heading."""
    chunk = chunk.strip(" ,*")
    if not chunk:
        return
    # Keep a whole line together for evidence when individual items have no labels.
    suffix = _SUFFIX.search(chunk)
    if not suffix:
        groups[section].append(chunk)
        return
    # A final plural label applies to the entire list. Explicit parentheticals
    # and items under a heading stay local to one comma-separated term.
    plural = chunk[: suffix.start()].casefold().endswith(" are")
    unheaded = section == "draft" and "(" not in suffix[0] and suffix.end() == len(chunk)
    terms = [chunk] if plural or unheaded else chunk.split(",")
    for term in terms:
        label = _SUFFIX.search(term)
        role = section
        if label and not _NOT_REQUIRED.search(term):
            required = label["label"].casefold() in {"required", "mandatory"}
            role = "required" if required else "preferred"
            term = term[: label.start()].removesuffix(" is").removesuffix(" are")
        groups.setdefault(role, []).append(term.strip())


def _sections(text: str) -> dict[str, list[str]]:
    """Keep the current heading across bullet lines. Stop at unrelated headings."""
    groups: dict[str, list[str]] = {"draft": [], "other": []}
    section = "draft"
    for line in _lines(text):
        for clause in re.split(r";|(?<=\.) ", line):
            clause = clause.strip().lstrip("#*-• ")
            pos = 0
            for heading in _HEADING.finditer(clause):
                # Only allow an inline heading with punctuation, e.g. "Preferred:".
                if heading.start() and not heading[0].rstrip().endswith((":", "-")):
                    continue
                _append(groups, section, clause[pos : heading.start()])
                section = heading.lastgroup or "draft"
                groups.setdefault(section, [])
                pos = heading.end()
            _append(groups, section, clause[pos:])
    return groups


def extract_job(text: str, *, include_guidance: bool = True) -> dict:
    """Set include_guidance=False when corrections change the draft or denominator."""
    groups = _sections(text)
    preferred, notes = _detect(
        groups.get("preferred", []), "the preferred skills", explicit=True
    )
    required, warnings = _detect(
        groups.get("required", groups["draft"]),
        "the requirements",
        explicit="required" in groups,
    )
    warnings.extend(notes)
    draft = "required" not in groups and ("preferred" not in groups or bool(required))
    if include_guidance and draft and required:
        warnings.append(
            "No clear required section. Confirm the draft requirements before using coverage."
        )
    if "required" in groups and _detect(groups["draft"], "the introduction")[0]:
        warnings.append(
            "Skills before the first heading were excluded. Check the requirements."
        )
    if include_guidance and not required:
        warnings.append(
            "No required skills were recognized. Add requirements to calculate coverage."
        )
    if required.keys() & preferred.keys():
        warnings.append("Skills listed in both sections count as required only.")
        preferred = {key: quote for key, quote in preferred.items() if key not in required}
    return {
        "required": sorted(required),
        "preferred": sorted(preferred),
        "evidence": required | preferred,
        "warnings": warnings,
        "draft": draft,
    }
