"""Source sets for the AP histories: a source and three questions on it.

On the exam every multiple-choice question belongs to a set of three or four on a source
(docs/gap-report.md, C). The sets are in ``history_sets_apush.py``, ``history_sets_world.py``
and ``history_sets_euro.py``, each with a list ``SETS`` of

    {"id": "jefferson-embargo", "difficulty": "medium",
     "source": text(title, body, credit) | table(caption, headers, rows) | figure(spec)
               | image(id, title, alt, credit) | several(title, [...]),
     "questions": [(skill, subskill, prompt, right, [(wrong, note), x3], explanation), x3]}

The right answer comes first; the options are shuffled by the set's own random stream, so
adding a set changes no other. Each question is filed under the skill (topic) it tests, all
at the set's difficulty.
"""
from __future__ import annotations

import importlib
import random
import zlib
from pathlib import Path

from .util import mc

MODULES = {"apush": "history_sets_apush", "apworld": "history_sets_world", "apeuro": "history_sets_euro"}
MORE = {"apeuro": ("history_sets_euro2",)}
TAG = "source-set"
LETTERS = "ABCD"


def text(title, body, credit):
    """A primary or secondary text with its source line, as the exam prints it."""
    return {"type": "passage", "title": title, "text": f"{body}\n\n{credit}"}


def table(caption, headers, rows):
    return {"type": "table", "table": {"caption": caption, "headers": list(headers), "rows": [[str(c) for c in r] for r in rows]}}


def figure(spec):
    """A chart or map built with figures.py or map_figures.py."""
    return {"type": "figure", "figure": spec}


def image(id, title, alt, credit):
    """A picture: a cartoon, a poster, a photograph, an old map.

    ``id`` is "<exam>-<slug>"; the file is assets/images/sources/<id>.webp and its record is in
    content/images/<exam>.json (tools/dev/add_image.py makes both). ``alt`` says everything that is
    seen and every word that can be read, and nothing about what it means; ``credit`` is the line
    under the picture: maker, title, place, date."""
    return {"type": "image", "title": title, "image": {"id": id, "alt": alt, "credit": credit}}


def several(title, parts):
    return {"type": "set", "title": title, "parts": list(parts)}


def load(exam_id):
    name = MODULES[exam_id]
    if not (Path(__file__).parent / f"{name}.py").exists():
        return []
    more = MORE.get(exam_id, ())                             # later sets come after the old ones, which keep their ids
    return [s for m in (name, *more) for s in importlib.import_module(f"{__package__}.{m}").SETS]


def build_sets(exam_id):
    out = []
    for s in load(exam_id):
        rng = random.Random(zlib.crc32(f"{exam_id}:{s['id']}".encode()))
        places = [rng.randrange(4) for _ in s["questions"]]    # independent, so one answer rules nothing out for the next
        questions = []
        for place, (skill, sub, prompt, right, wrong, why) in zip(places, s["questions"]):
            rest = list(wrong)
            rng.shuffle(rest)
            rows = rest[:place] + [(right, "Correct. " + why)] + rest[place:]
            questions.append((skill, mc(prompt, [o for o, _ in rows], place, [n for _, n in rows], subskill=sub, qtype="passage_reading" if s["source"]["type"] == "passage" else "data_interpretation",
                                        explanation=why, tags=["history", TAG, f"passage-set:{exam_id}-{s['id']}"], est=60, stimulus=s["source"])))
        out.append({"id": s["id"], "file": f"source-{s['id']}", "difficulty": s["difficulty"], "questions": questions})
    return out
