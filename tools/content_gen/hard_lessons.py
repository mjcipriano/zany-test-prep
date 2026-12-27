"""What the hard tier teaches that the easier tiers do not.

Until v3.19.0 every skill showed the same teaching screens at easy, medium and hard, and
nothing taught a student how to plan a problem of several steps (docs/gap-report.md, B).
A course's screens for its hard lessons are in a module of their own, ``hard_lessons_<name>.py``,
with

    HARD = {"related_rates": [screen(title, body, points, example), ...], ...}

Skill names are shared between courses (AP Precalculus, the ACT and the SAT all have a
"polynomials"), so a module written for certain courses names them, and no other course
gets its screens:

    EXAMS = ("apprecalc",)      # leave it out when no other course has a skill of that name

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


def modules() -> list:
    """(name, its screens, the exams it is for or None for every exam) of each module written so far."""
    out = []
    for name in MODULES:
        if (Path(__file__).parent / f"hard_lessons_{name}.py").exists():
            mod = importlib.import_module(f"{__package__}.hard_lessons_{name}")
            out.append((name, mod.HARD, getattr(mod, "EXAMS", None)))
    return out


def load(exam_id: str | None = None) -> dict:
    """skill -> its hard-tier screens in one exam. Without an exam: the modules that are for every exam.
    Two modules may both have a skill as long as no exam gets both."""
    found, source = {}, {}
    for name, hard, exams in modules():
        if exams is not None and exam_id not in exams:
            continue
        for skill, screens in hard.items():
            if skill in found:
                raise ValueError(f"hard-tier screens for {skill} are written twice: "
                                 f"hard_lessons_{source[skill]}.py and hard_lessons_{name}.py")
            found[skill], source[skill] = list(screens), name
    return found


def for_tier(card: dict, skill: str, difficulty: str, hard: dict, added=()) -> dict:
    """The teaching card of one tier. `added` holds screens that other modules put at the end of
    every tier's card (how the exam asks, how to read its data); they stay. A hard lesson is the
    summary, the hard-tier screens, as many of the card's other screens as fit (they hold formulas
    the hard questions still need, and a student may start at this tier), then `added`."""
    if difficulty != "hard" or skill not in hard:
        return {**card, "screens": list(card.get("screens", [])) + list(added)} if added else dict(card)
    summary = {k: v for k, v in card.items() if k in ("title", "body", "key_points")}
    first, *others = card.get("screens") or [summary]
    room = MAX_SCREENS - 1 - len(hard[skill]) - len(added)
    if room < 0:
        raise ValueError(f"{skill}: {MAX_SCREENS - room} hard-tier screens; at most {MAX_SCREENS}")
    return {**card, "screens": [first, *hard[skill], *others[:room], *added]}
