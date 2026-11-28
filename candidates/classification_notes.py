"""Separate optional classification notes from actionable profile ambiguities."""

import re


def is_classification_note(value: str) -> bool:
    text = value.strip()
    return bool(
        re.fullmatch(
            r"(?:role[_ -]family is (?:other|unknown) based on ['\"][^'\"\n]+['\"]\.?"
            r"|(?:role[_ -]family|seniority) (?:is )?(?:not (?:explicitly )?"
            r"(?:stated|specified|determined)|unknown)(?: in (?:the )?CV)?\.?"
            r"|(?:Role family|Seniority) could not be verified from the CV; "
            r"left Not determined\.)",
            text,
            flags=re.I,
        )
    )


def review_ambiguities(profile) -> tuple[str, ...]:
    return tuple(x for x in profile.ambiguities if not is_classification_note(x))


def classification_notes(profile) -> tuple[str, ...]:
    return tuple(x for x in profile.ambiguities if is_classification_note(x))
