"""Long, ACT-length reading passages served as whole passage sets.

The shared pool in passages.py uses short passages with one question per skill
per passage. Real ACT Reading is four long passages (one of them a paired set)
with about nine questions each, so this module adds original ~650-800 word
passages in the four ACT genres plus paired-passage sets, each carrying a full
nine-question set (passages_long_sets.py, passages_long_paired.py, and the sets of
v3.21 in passages_long_sets2.py, two of which come with tables, as one passage of a
real form may).

Every question in a set keeps the set's passage as its stimulus and is tagged
``passage-set:<id>`` so the app can keep a set together (the timed test's
Reading module deals whole sets; see dealTestModules in
lib/features/test/timed_test_screen.dart). Each question is filed under the
reading skill it trains (main idea, details, inferences, words in context,
purpose/structure, comparing passages), so mastery credit lands on the existing
skills and no new skill or lesson track is needed. The generator writes one
practice-bank file per set (ExamPlan.long_passage_sets).
"""
from __future__ import annotations

import random

from .passages import _shuffle
from .passages_long_paired import LONG_PAIRED as FIRST_PAIRED
from .passages_long_sets import LONG_PASSAGES as FIRST_PASSAGES
from .passages_long_sets2 import PAIRED2, PASSAGES2
from .util import mc

LONG_PASSAGES = [*FIRST_PASSAGES, *PASSAGES2]
LONG_PAIRED = [*FIRST_PAIRED, *PAIRED2]

GENRE_LABELS = {
    "literary": "Literary Narrative",
    "social": "Social Science",
    "humanities": "Humanities",
    "natural": "Natural Science",
}

# kind -> (skill, subskill, tag). Skills/subskills exist in the ACT skills.yaml. The kinds
# after "comparison" name the question forms that ACT lists for its Reading section
# (content/coverage/act-english-reading.json says which set asks which).
KINDS = {
    "main_idea": ("main_idea", "central_idea", "main-idea"),
    "detail": ("command_of_evidence", "textual_evidence", "detail"),
    "inference": ("inferences", "implied_meaning", "inference"),
    "view": ("inferences", "implied_meaning", "authors-view"),
    "vocab": ("words_in_context", "vocabulary", "vocabulary"),
    "function": ("text_structure_purpose", "authors_purpose", "purpose"),
    "structure": ("text_structure_purpose", "overall_structure", "structure"),
    "comparison": ("cross_text_connections", "compare_viewpoints", "cross-text"),
    "approach": ("cross_text_connections", "compare_viewpoints", "structure-of-both"),
    "parallel_detail": ("cross_text_connections", "compare_viewpoints", "detail-in-both"),
    "paragraph_point": ("main_idea", "summary", "paragraph-point"),
    "summary": ("main_idea", "summary", "summary"),
    "paraphrase": ("main_idea", "summary", "paraphrase"),
    "sequence": ("command_of_evidence", "textual_evidence", "order-of-events"),
    "claim": ("command_of_evidence", "textual_evidence", "claim"),
    "reasoning": ("command_of_evidence", "textual_evidence", "strengthen-weaken"),
    "fact_opinion": ("command_of_evidence", "textual_evidence", "fact-or-opinion"),
    "graphic": ("command_of_evidence", "quantitative_evidence", "graphic"),
    "graphic_text": ("command_of_evidence", "quantitative_evidence", "graphic-and-text"),
    "contrast": ("inferences", "implied_meaning", "contrast"),
    "generalization": ("inferences", "implied_meaning", "sweeping-statement"),
    "connotation": ("words_in_context", "precise_word_choice", "connotation"),
    "figurative": ("words_in_context", "precise_word_choice", "figurative"),
    "narrator": ("text_structure_purpose", "authors_purpose", "narrator"),
    "pov_shift": ("text_structure_purpose", "authors_purpose", "point-of-view"),
    "persuasion": ("text_structure_purpose", "authors_purpose", "persuasion"),
}

SET_TAG_PREFIX = "passage-set:"
QUESTIONS_PER_SET = 9
EST_SECONDS = 75  # ~40 min for 36 items, reading time included


def is_paired(pset: dict) -> bool:
    return "paragraphs_a" in pset


def join_paragraphs(paragraphs) -> str:
    """Paragraphs are separated by a blank line; the app numbers them."""
    return "\n\n".join(paragraphs)


def all_sets() -> list:
    return [*LONG_PASSAGES, *LONG_PAIRED]


def word_count(pset: dict) -> int:
    paras = (pset["paragraphs_a"] + pset["paragraphs_b"]) if is_paired(pset) \
        else pset["paragraphs"]
    return sum(len(p.split()) for p in paras)


def _table(caption, headers, rows) -> dict:
    return {"type": "table", "table": {"caption": caption, "headers": list(headers), "rows": [list(r) for r in rows]}}


def stimulus_for(pset: dict) -> dict:
    title = f"{GENRE_LABELS[pset['genre']]}: {pset['title']}"
    if is_paired(pset):
        return {"type": "paired_passages", "title": title,
                "text": join_paragraphs(pset["paragraphs_a"]),
                "text_b": join_paragraphs(pset["paragraphs_b"])}
    text = {"type": "passage", "title": title, "text": join_paragraphs(pset["paragraphs"])}
    if not pset.get("tables"):
        return text
    # the passage and its tables, shown one under another as in a science set
    return {"type": "set", "title": title, "parts": [text, *(_table(*t) for t in pset["tables"])]}


def set_questions(pset: dict, rng: random.Random) -> list:
    """(skill, body) for every question of one set, in authored order, with the
    options shuffled (seeded) so the key is not always in the authored slot."""
    stim = stimulus_for(pset)
    out = []
    for kind, prompt, options, ci, rats, expl in pset["questions"]:
        skill, subskill, tag = KINDS[kind]
        options, ci, rats = _shuffle(rng, options, ci, rats)
        body = mc(prompt, options, ci, rats, subskill=subskill, qtype="passage_reading",
                  explanation=expl, est=EST_SECONDS, stimulus=stim,
                  tags=["reading", "long-passage", tag, f"genre:{pset['genre']}",
                        SET_TAG_PREFIX + pset["id"]])
        out.append((skill, body))
    return out


def build_passage_sets(rng: random.Random) -> list:
    """Every set as {"id", "difficulty", "questions": [(skill, body), ...]}."""
    return [{"id": s["id"], "difficulty": s["difficulty"],
             "questions": set_questions(s, rng)} for s in all_sets()]
