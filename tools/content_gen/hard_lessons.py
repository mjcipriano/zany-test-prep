"""What the hard tier teaches that the easier tiers do not.

Until v3.19.0 every skill showed the same teaching screens at easy, medium and hard, and
nothing taught a student how to plan a problem of several steps (docs/gap-report.md, B).
A course's screens for its hard lessons are in a module of their own, ``hard_lessons_<name>.py``,
with

    HARD = {"related_rates": [screen(title, body, points, example), ...], ...}

A skill has one to three screens. The hard lesson then opens with the first screen of the
skill's card (the summary, as a reminder) and goes on to these; the easy and medium lessons
keep the whole card. At least one screen carries a worked example of several steps, written
as numbered steps a student could copy, and every number in it is worked out again in the
module's test.
"""
from __future__ import annotations

import importlib
from pathlib import Path

MODULES = ("calc", "precalc", "physics", "chem", "stats", "econ", "csp", "bio", "env", "psych", "gov", "hug",
           "history", "english", "sat_math", "act")
MAX_SCREENS = 5     # content/schemas/lesson.schema.json


def screen(title, body, points, example=None):
    out = {"title": title, "body": body, "key_points": list(points)}
    if example:
        out["worked_example"] = example
    return out


def load() -> dict:
    """skill -> its hard-tier screens, from every module that has been written."""
    found = {}
    for name in MODULES:
        if not (Path(__file__).parent / f"hard_lessons_{name}.py").exists():
            continue
        for skill, screens in importlib.import_module(f"{__package__}.hard_lessons_{name}").HARD.items():
            if skill in found:
                raise ValueError(f"hard-tier screens for {skill} are written twice")
            found[skill] = list(screens)
    return found


def for_tier(card: dict, skill: str, difficulty: str, hard: dict, added=()) -> dict:
    """The teaching card of one tier. `added` holds screens that other modules put at the end of
    every tier's card (how the exam asks, how to read its data); they stay."""
    if difficulty != "hard" or skill not in hard:
        return {**card, "screens": list(card.get("screens", [])) + list(added)} if added else dict(card)
    summary = {k: v for k, v in card.items() if k in ("title", "body", "key_points")}
    screens = [card["screens"][0] if card.get("screens") else summary, *hard[skill], *added]
    if len(screens) > MAX_SCREENS:
        raise ValueError(f"{skill}: {len(screens)} hard-tier screens; at most {MAX_SCREENS}")
    return {**card, "screens": screens}
