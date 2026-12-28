"""A third wrong definition and three near-miss situations for each concept (a fourth of each for five choices).

With these, a question answered by a definition shows three wrong definitions
written for that term, and a question answered by a situation shows three
situations written to look like the term and miss it. No wrong option is then
the right answer to another question.

One line per term:  term :: third wrong definition :: near miss | near miss | near miss

A course with five answer choices needs a fourth of each, with "|" between the two definitions:
term :: third wrong definition | fourth wrong definition :: near miss | near miss | near miss | near miss
Until a term has a fourth, concept_gen takes the fifth choice from another term.

A near miss is a short scene that a student who half-knows the term would
pick: it shares the setting or the surface of the idea and lacks the feature
that defines it. It must not be a fair example of the term.

The text lives in wrong_more_<course>.py; importing this module adds the third
definitions to ``wrong_concepts.WRONG`` and fills ``NEAR``.
"""
from __future__ import annotations

import importlib

from .wrong_concepts import WRONG

NEAR: dict[str, dict[str, tuple[str, ...]]] = {}
COURSES = ("env", "mac", "mic", "csp", "lit", "hug", "psy", "gov", "bio", "stat", "lang")     # those that have a file


def read(key: str, block: str) -> None:
    table, near = WRONG[key], NEAR.setdefault(key, {})
    for raw in block.strip().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("::")]
        assert len(parts) == 3, line
        term, more, scenes = parts
        more = [d.strip().rstrip(".") for d in more.split("|")]
        scenes = tuple(s.strip() for s in scenes.split("|"))
        assert term in table and term not in near, f"{key}: unknown or repeated term: {term}"
        assert len(table[term]) == 2, f"{key}: {term} already has a third wrong definition"
        assert len(more) in (1, 2) and all(more) and len(set(more)) == len(more), line
        assert len(scenes) in (3, 4) and all(scenes) and len(set(scenes)) == len(scenes), line
        assert all(s[-1] in ".?!”" for s in scenes), f"{key}: a scene needs its full stop: {line}"
        table[term] = list(table[term]) + more
        near[term] = scenes


for _key in COURSES:
    try:
        _mod = importlib.import_module(f"{__package__}.wrong_more_{_key}")
    except ModuleNotFoundError:
        continue
    read(_key, _mod.TEXT)
