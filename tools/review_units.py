#!/usr/bin/env python3
"""The pieces of content a reviewer reads, and a fingerprint of the exact text of each.

95,000 questions are made from a few thousand pieces. A review is logged against a piece
(a *unit*), so that one lookup covers every question made from it:

    fact:<skill>/<term>      one row of a concept or history table, with its wrong answers
    form:<module>.<name>     a question form that turns those rows into questions
    family:<module>.<name>   a question type whose numbers or words are drawn by code
    set:<title>              a text, picture or source and the fixed questions on it
    pool:<skill>             fixed questions with no text of their own
    card:<skill>             the teaching screens of a skill, all tiers
    task:<id>                a free-response task with its model answer and rubric

Each unit has *items*, short hashes of the text a student sees. A family's hash is taken
from questions drawn with fixed seeds: tidying its code changes nothing, changing what it
asks does. ``content/reviews/units/<exam>.json`` holds the index of what ships; it is
written by ``review_log.py index`` after a content build and never edited by hand.
"""
from __future__ import annotations

import collections
import hashlib
import inspect
import json
import random
import re
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "content" / "reviews" / "units"
DRAWS = 12                                    # per tier, for a family's fingerprint
HISTORY = ("apush_gen", "world_gen", "euro_gen")
TIERS = ("easy", "medium", "hard")


def digest(value) -> str:
    raw = value if isinstance(value, str) else json.dumps(value, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(raw.encode()).hexdigest()[:10]


def slug(text: str, words: int = 8) -> str:
    text = text.lower().replace("’", "").replace("'", "")
    return "-".join(re.findall(r"[a-z0-9]+", text)[:words]) or "untitled"


def right(q) -> str:
    if q.get("choices"):
        return next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
    return str((q.get("answer") or {}).get("value"))


def question_view(q) -> dict:
    """What a student sees of a question, without ids or the order of the options."""
    notes = q.get("distractor_rationales") or {}
    return {"prompt": q["prompt"], "right": right(q), "explanation": q.get("explanation"), "stimulus": q.get("stimulus"),
            "options": sorted([c["text"], c.get("rationale") or notes.get(c["id"]) or ""] for c in q.get("choices") or [])}


def module_of(fn) -> str:
    return fn.__module__.rsplit(".", 1)[-1]


def table_rows() -> dict:
    """fact unit id -> (skill, name, text to review) for every concept and history table."""
    from content_gen import apush_gen, concept_gen, euro_gen, world_gen
    out = {}
    for skill, rows in concept_gen.ROWS.items():
        short = skill.split("_")[0]
        for term, meaning, one, two, group in rows:
            out[f"fact:{skill}/{slug(term)}"] = (skill, term, {
                "term": term, "definition": meaning, "situations": [one, two], "group": group,
                "wrong definitions": list(concept_gen.WRONG.get(short, {}).get(term, ())),
                "near-miss situations": list(concept_gen.NEAR.get(short, {}).get(term, ()))})
    def event(skill, row, wrong, notes=None):
        name, year, what, cause, effect, group = row[:6]
        out[f"fact:{skill}/{slug(name)}"] = (skill, name, {
            "development": name, "year": year, "description": what, "cause": cause, "effect": effect, "group": group,
            "wrong": {k: list(v) for k, v in wrong.get(name, {}).items()},
            **({"notes on the wrong": {k: list(v) for k, v in notes[name].items()}} if notes else {})})
    for skill, _period, _title, entries in apush_gen.topics():
        for row in entries:
            event(skill, row, apush_gen.WRONG, {row[0]: apush_gen.NOTES[apush_gen.slug(row[0])]})
    for mod in (world_gen, euro_gen):
        for skill, (_unit, _title, rows) in mod.TOPICS.items():
            for row in rows:
                event(skill, row, mod.WRONG, getattr(mod, "NOTES", None))
    return out


def family_draws(fn, per_tier: int = DRAWS, seed: str = "review", choices: int = 4) -> list:
    """(tier, body) for draws with fixed seeds, with the exam's number of answer choices; a tier
    the family does not have is left out."""
    from content_gen import registry, util
    util.set_option_count(choices)
    out = []
    for tier in TIERS:
        rng = random.Random(zlib.crc32(f"{seed}/{fn.__name__}/{tier}".encode()))
        got = []
        for _ in range(per_tier):
            try:
                got.append((tier, registry.run_family(fn, rng, tier)))
            except (KeyError, IndexError, ValueError, AssertionError, RuntimeError, TypeError):
                break
        out += got
    util.set_option_count(4)
    return out


class Exam:
    """One exam, built in memory, and the units its questions come from."""

    def __init__(self, exam: str):
        import generate_content
        from content_gen import registry
        registry.USED.clear()
        self.exam = exam
        built = generate_content.generate(exam)
        self.choices = built.plan.default_option_count
        self.fns = {name: list(fns) for name, fns in registry.USED.items()}
        self.lessons = built.lessons
        self.questions = [q for qs in built.questions_by_lesson.values() for q in qs] \
            + [q for _, qs in built.bank_files.values() for q in qs]
        from content_gen import free_response
        self.tasks = free_response.items(exam)
        self.rows = table_rows()
        self.by_skill = collections.defaultdict(list)
        for uid, (skill, name, _text) in self.rows.items():
            self.by_skill[skill].append((uid, name[0].upper() + name[1:]))
        self.units = {}                       # id -> {"n": questions, "items": {hash: text}}
        self.of_question = {}                 # question id -> unit ids
        self._collect()

    def _add(self, uid, text, key=None, count=1):
        unit = self.units.setdefault(uid, {"n": 0, "items": {}})
        unit["items"].setdefault(key or digest(text), text)
        unit["n"] += count
        return uid

    def _collect(self):
        texts = collections.defaultdict(set)  # a title shared by many texts names none of them
        for q in self.questions:
            s = q.get("stimulus") or {}
            if s.get("title"):
                texts[s["title"]].add(digest(s))
        forms, prints = {}, {}
        for q in self.questions:
            tags = q.get("tags") or []
            family = next((t[7:] for t in tags if t.startswith("family:")), None)
            group = next((t.split(":", 1)[1] for t in tags if t.startswith(("passage-set:", "topic:"))), None)
            fn = (self.fns.get(family) or [None])[0]
            module = module_of(fn) if fn else ""
            s = q.get("stimulus") or {}
            uids = []
            if fn is None or group or (module in HISTORY and s.get("type") == "passage"):
                view = question_view(q)
                if group:
                    uid = f"set:{group}"
                elif s.get("title"):
                    uid = f"set:{slug(s['title'])}"
                    if len(texts[s["title"]]) > 3:
                        body = s.get("text") or s.get("text_a") or json.dumps(s, ensure_ascii=False)
                        uid += "/" + slug(body if isinstance(body, str) else str(body), 5)
                elif s:
                    uid = f"set:{q['skill']}/{slug(q['prompt'], 6)}"
                else:
                    uid = f"pool:{q['skill']}"
                uids.append(self._add(uid, view))
            elif module == "concept_gen" or module in HISTORY:
                name = fn.__name__ if module in HISTORY else fn.__name__.rsplit("_", 1)[-1]
                if name not in forms:
                    forms[name] = inspect.getsource(fn)
                uids.append(self._add(f"form:{module}.{name}", forms[name]))
                why = q.get("explanation") or ""
                for uid, shown in self.by_skill[q["skill"]]:
                    if shown in why or shown[0].lower() + shown[1:] in why:
                        uids.append(self._add(uid, self.rows[uid][2]))
            else:
                # Two modules may use one name, and one factory may make several families of a name:
                # the question then rests on all of them.
                for one in self.fns[family]:
                    if one not in prints:
                        prints[one] = digest([[t, question_view(b)] for t, b in family_draws(one, choices=self.choices)])
                    uid = f"family:{module_of(one)}.{family}"
                    if uid in uids:
                        self.units[uid]["items"].setdefault(prints[one], {"family": family})
                    else:
                        uids.append(self._add(uid, {"family": family, "doc": (one.__doc__ or "").strip()}, key=prints[one]))
            self.of_question[q["question_id"]] = uids
        for skill, rows in self.by_skill.items():          # a row no question happens to use still ships in lessons
            if any(q["skill"] == skill for q in self.questions):
                for uid, _ in rows:
                    self._add(uid, self.rows[uid][2], count=0)
        for lesson in self.lessons:
            card = lesson["teaching_card"]
            for screen in [*(card.get("screens") or [{k: card.get(k) for k in ("body", "key_points")}]),
                           {"worked_example": card.get("worked_example")}]:
                self._add(f"card:{lesson['skill']}", screen, count=0)
            self.units[f"card:{lesson['skill']}"]["n"] += 1
        for task in self.tasks:
            self._add(f"task:{task['id']}", task, count=0)

    def index(self, fingerprint: str) -> dict:
        return {"exam": self.exam, "content_fingerprint": fingerprint, "questions": len(self.questions),
                "units": {uid: {"n": u["n"], "items": sorted(u["items"])} for uid, u in sorted(self.units.items())}}
