"""Conservative parsing of explicit CEFR minimum requirements."""

import re

from matching.models import normalize_taxonomy_value

CEFR_LEVELS = {
    value: index for index, value in enumerate(("A1", "A2", "B1", "B2", "C1", "C2"))
}
_NAME = r"[^\W\d_]+(?:[ -][^\W\d_]+)*?"
_REQUIREMENT = re.compile(
    rf"^(?P<language>{_NAME})\s*(?:[:(-]\s*)?"
    r"(?:(?:at least|at|minimum(?: level)?|level)\s+)?"
    r"(?P<level>[ABC][12])\s*\)?\s*(?:level\s*)?"
    r"(?:or higher|or above|and above|minimum|\+)?$",
    flags=re.I,
)


def parse_language_minimum(value: str) -> tuple[str, str] | None:
    match = _REQUIREMENT.fullmatch(" ".join(value.split()))
    if not match:
        return None
    return normalize_taxonomy_value(match["language"]), match["level"].upper()


def explicit_cefr_level(value: str | None) -> str | None:
    if not isinstance(value, str):
        return None
    match = re.fullmatch(
        r"(?:CEFR\s+)?([ABC][12])(?:\s*(?:[-:]\s*|\(\s*)"
        r"(?:beginner|elementary|intermediate|upper-intermediate|advanced|proficient)\s*\)?)?",
        value.strip(),
        flags=re.I,
    )
    return match[1].upper() if match else None
