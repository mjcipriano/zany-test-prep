"""Exam-length sets for AP English Language: the passages of lang_reading2 and the drafts
of lang_writing2, built as whole sets.

Each set becomes one practice-bank file with its questions in the order of the text, each
filed under the skill it tests, at the tier of the text. All carry the tag
``passage-set:lang-<id>``, so the practice test deals a set together, and one of the tags
the test's rules ask for (Course ``sets`` in ap_exams2.py):

    reading-earlier   a text first printed before 1900
    reading-later     a text of 1900 or after, the two written for this app included
    writing-draft     an exam-length student draft

The right answer comes first in the source; each set places it by a random stream of its
own, so adding a set changes no other.
"""
from __future__ import annotations

import random
import zlib

from .ap_core import passage
from .lang_reading2 import SETS2, numbered
from .lang_writing2 import DRAFTS2
from .util import mc

SET_TAG = "passage-set:"
SKILLS = {"sit": "lang_situation", "cla": "lang_claims", "rea": "lang_reasoning", "sty": "lang_style",
          "aud": "lang_audience", "evi": "lang_evidence", "org": "lang_organization", "rev": "lang_revision"}
SUBSKILLS = {"sit": "rhetorical_situation", "cla": "claims_evidence", "rea": "reasoning_organization", "sty": "style",
             "aud": "rhetorical_situation", "evi": "claims_evidence", "org": "reasoning_organization", "rev": "style"}
TERM = {"easy": 85, "medium": 90, "hard": 95}      # seconds a reading question may take, its share of the reading included


def stimulus(s):
    """The text as the student sees it: a line of background where one is needed, then the numbered text."""
    if "paragraphs" not in s:
        return passage(s["text"], f"{s['title']} · a student’s draft")
    text = numbered(s["paragraphs"])
    return passage(f"{s['note']}\n\n{text}" if s["note"] else text, f"{s['title']} · {s['source']}")


def _build(s, kind, tags, est):
    rng = random.Random(zlib.crc32(f"lang:{s['id']}".encode()))
    stim = stimulus(s)
    # each letter two or three times in twelve questions, twice in eight, in an order drawn for the set
    n = len(s["questions"])
    places = [i % 4 for i in range(n)]
    rng.shuffle(places)
    questions = []
    for place, (key, prompt, right, wrong, why) in zip(places, s["questions"]):
        rest = list(wrong)
        rng.shuffle(rest)
        rows = rest[:place] + [(right, "Correct. " + why)] + rest[place:]
        questions.append((SKILLS[key], mc(
            prompt, [text for text, _ in rows], place, [note for _, note in rows], subskill=SUBSKILLS[key],
            qtype="passage_reading", explanation=why, est=est, stimulus=stim,
            tags=["english_language", kind, *tags, f"{SET_TAG}lang-{s['id']}"])))
    return {"id": s["id"], "file": f"{kind}-{s['id']}", "difficulty": s["tier"], "questions": questions}


def build_sets():
    return ([_build(s, "reading", ["reading-" + s["era"]], TERM[s["tier"]]) for s in SETS2]
            + [_build(d, "writing", ["writing-draft"], 70) for d in DRAFTS2])
