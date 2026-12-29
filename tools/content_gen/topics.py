"""Questions written topic by topic for the AP courses (v3.21).

``content/coverage/<exam>.json`` lists every topic of a course's official description and the
pieces of content that test it. Where a topic had no question, a module ``topics_<name>.py``
in this folder supplies some. It is found by its name; nothing has to be registered. It may hold

``SETS``     {exam id: [set, ...]}, hand-written questions, one to four on a source or on none:

    {"id": "ph-of-a-weak-base", "difficulty": "hard",
     "source": None | table(...) | text(...) | figure(...) | image(...),   # from history_sets
     "questions": [(skill, subskill, prompt, right, [(wrong, note), ...], explanation), ...]}

    The right answer comes first and the options are shuffled by the set's own random stream. A set may
    add ``"tags": [...]``, the ones its course's practice test deals sets by (``sets`` in exam.yaml).

``COURSE``   {exam id: [(skill, family, count), ...]}, computed families as in ap_data.py, with
             ``count`` a number for every tier or a dictionary of tiers.

``SCREENS``  {skill: [(title, body, [points]), ...]}, lesson screens that teach the topic; each is
             shown at every tier whose lesson has room (five screens at most).

Everything here is dealt after the rest of the course from streams of its own, so adding a set or
a family changes no other question.
"""
from __future__ import annotations

import importlib
import random
import zlib
from pathlib import Path

from .history_sets import figure, image, several, table, text  # noqa: F401  (for the modules)
from .util import mc

SINGLE, GROUP = "topic", "passage-set"
HISTORIES = ("apush", "apworld", "apeuro")     # their practice tests are dealt from sets of three on a source


def modules():
    here = Path(__file__).parent
    return [importlib.import_module(f"{__package__}.{p.stem}") for p in sorted(here.glob("topics_*.py"))]


def families():
    """(exam id, skill, family, count) of every module."""
    for mod in modules():
        for exam_id, rows in getattr(mod, "COURSE", {}).items():
            for row in rows:
                yield (exam_id, *row)


def screens(exam_id, skill):
    out = []
    for mod in modules():
        if exam_id in {*getattr(mod, "SETS", {}), *getattr(mod, "COURSE", {})}:
            out += [{"title": t, "body": b, "key_points": list(p)} for t, b, p in getattr(mod, "SCREENS", {}).get(skill, ())]
    return out


def build_sets(exam_id, choices=4):
    """The hand-written sets of a course, options in their final order. A set of two or more
    questions carries the tag by which the app keeps them together."""
    out, seen = [], set()
    for mod in modules():
        for s in getattr(mod, "SETS", {}).get(exam_id, ()):
            name = f"{exam_id}-{s['id']}"
            assert name not in seen, f"two sets are called {name}"
            seen.add(name)
            rng = random.Random(zlib.crc32(f"topics:{name}".encode()))
            source, together = s.get("source"), len(s["questions"]) > 1
            assert source or not together, f"{name}: several questions need a source"
            tags = ["by-topic", *s.get("tags", ())]
            if exam_id in HISTORIES and len(s["questions"]) >= 3:
                tags.append("source-set")
            questions = []
            for skill, sub, prompt, right, wrong, why in s["questions"]:
                rows = list(wrong[:choices - 1])
                rng.shuffle(rows)
                place = rng.randrange(len(rows) + 1)
                rows.insert(place, (right, "Correct. " + why))
                kind = {"passage": "passage_reading"}.get((source or {}).get("type"), "data_interpretation" if source else "multiple_choice")
                questions.append((skill, mc(prompt, [o for o, _ in rows], place, [n for _, n in rows], subskill=sub, qtype=kind,
                                            explanation=why, tags=[*tags, f"{GROUP if together else SINGLE}:{name}"],
                                            est=s.get("seconds", 75), stimulus=source)))
            out.append({"id": s["id"], "file": f"topic-{s['id']}", "difficulty": s["difficulty"], "questions": questions})
    return out
