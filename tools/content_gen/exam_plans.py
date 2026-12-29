"""Per-exam generation plans (SAT, ACT).

A plan says, for one exam, which skills get lessons, how many items each
difficulty tier holds, where the items come from (family registry, authored
pools, reading passages), how many answer choices each domain uses, how big the
practice bank is, and which exam-specific transforms to apply (e.g. the ACT
English "NO CHANGE" format). ``tools/generate_content.py`` just walks a plan.
"""
from __future__ import annotations

import random
import re
from dataclasses import replace, dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import registry
from .util import LETTERS, typed_key_fits

Tier = Tuple[str, int]

# ---- lesson tier shapes ------------------------------------------------------
STD3: Tuple[Tier, ...] = (("easy", 20), ("medium", 20), ("hard", 20))
SMALL3: Tuple[Tier, ...] = (("easy", 8), ("medium", 8), ("hard", 8))
CONV3: Tuple[Tier, ...] = (("easy", 24), ("medium", 24), ("hard", 24))
READ3: Tuple[Tier, ...] = (("easy", 14), ("medium", 14), ("hard", 14))  # 84 authored passages: 28 per band, the rest go to the bank
MID3: Tuple[Tier, ...] = (("easy", 16), ("medium", 16), ("hard", 16))
SYN3: Tuple[Tier, ...] = (("easy", 11), ("medium", 11), ("hard", 11))
SCI3: Tuple[Tier, ...] = (("easy", 12), ("medium", 12), ("hard", 12))


@dataclass(frozen=True)
class SkillSpec:
    """One skill track in a plan.

    kind:
      "family"     -> items come from the family registry (source = skill id
                      to look up; defaults to ``skill``)
      "rw_pool"    -> authored pool key ("concision", "synthesis") drawn in order
      "reading"    -> passages.build_reading(<source>) items
      "cross_text" -> passages.build_cross_text() items
      "authored"   -> the test's own hand-written questions, lessons and bank
                      alike (suite_split.authored; the two PSATs)
    """
    skill: str
    kind: str = "family"
    source: Optional[str] = None
    tiers: Tuple[Tier, ...] = STD3
    bank_per_tier: Optional[int] = None  # None -> plan default for the kind
    # Generate this skill from its own seeded RNG (and with table-aware
    # duplicate detection). Skills added to an existing exam set this so the
    # rest of that exam's bank stays byte-for-byte identical.
    isolated: bool = False
    # Draw only this skill's practice bank from its own seeded RNG; its lessons stay
    # on the exam's. For giving a bank to a skill that had none without changing any
    # question the exam already has.
    own_bank: bool = False

    @property
    def family_key(self) -> str:
        return self.source or self.skill


@dataclass
class ExamPlan:
    exam_id: str
    exam_name: str
    seed: int
    skills: List[SkillSpec]
    domain_slug: Dict[str, str]
    skill_titles: Dict[str, str]
    # answer choices per domain (ACT Math uses 5)
    option_count: Dict[str, int] = field(default_factory=dict)
    default_option_count: int = 4
    bank_per_kind: Dict[str, int] = field(default_factory=dict)
    no_bank_skills: frozenset = frozenset()
    # transforms applied to every finished body: fn(body, domain, rng) -> body
    transforms: List[Callable[[dict, str, random.Random], dict]] = field(default_factory=list)
    # family exclusion: fn(family_fn, domain) -> bool (True = skip this family)
    exclude_family: Callable[[Callable, str], bool] = lambda fn, domain: False
    # body acceptance after generation: fn(body, domain) -> bool
    accept_body: Callable[[dict, str], bool] = lambda body, domain: True
    # minimum items per lesson (schema requires 8)
    min_lesson_items: int = 8
    # A test pitched below the SAT (PSAT 8/9) builds each tier from easier
    # material: tier -> the family levels its questions cycle through.
    tier_levels: Dict[str, tuple] = field(default_factory=dict)
    # ...and reads only the easier part of the passage pool (1.0 = all of it).
    reading_ceiling: float = 1.0
    # emit the long passage sets (passages_long) into the practice bank, one
    # file per set, each item filed under the reading skill it trains
    long_passage_sets: bool = False
    english_essays: bool = False   # ACT English essays with ten questions each (act_essays.py)
    science_sets: bool = False     # ACT Science passage sets of six questions (act_science_sets.py)
    # Add the hand-written single-question texts of short_texts.py to the practice bank
    # (the SAT suite's current question forms).
    short_texts: bool = False
    # Count a table or figure stimulus as part of an item's identity when
    # de-duplicating (new exams; see util.item_signature_full).
    full_signatures: bool = False
    # De-duplicate on the question stem (prompt + right answer + data), so a
    # table-driven family cannot repeat a question with new distractors.
    stem_signatures: bool = False
    # Domains with typed (student-produced) questions: which places of every eight, in each
    # lesson and bank, hold one. Two in eight is the official quarter of SAT Math; one
    # place is even and one odd, so both meet every level of ``tier_levels``.
    typed_slots: Dict[str, Tuple[int, ...]] = field(default_factory=dict)

    def typed_at(self, domain: str, index: int) -> Optional[bool]:
        """Whether question ``index`` is typed; None where typed questions are not dealt by place."""
        slots = self.typed_slots.get(domain)
        return None if slots is None else index % 8 in slots
    # ---- the SAT suite (suite_split.py, and the PSAT block below) ----
    # Draw generated questions only from this test's share of all possible ones, and
    # hand-written texts only from its own, so that no question is on two tests of the suite.
    suite: bool = False
    # Families a test's own framework leaves out: name -> the levels left out ("emh").
    out_of_scope: Dict[str, str] = field(default_factory=dict)
    # Multi-step questions (hard_sat.py) of a skill the test does not have go to another of its skills.
    refile: Dict[str, str] = field(default_factory=dict)
    # Words that no math question or hard-tier lesson screen of this test may use: a second
    # guard, for families and screens that are not in ``out_of_scope`` by name.
    left_out: Optional[re.Pattern] = None

    def in_scope(self, family: str, level: str) -> bool:
        """Whether the test has this family at this level ("ty_" marks the typed form of another)."""
        return all(level[0] not in self.out_of_scope.get(name, "") for name in (family, family.removeprefix("ty_")))

    def level(self, tier: str, index: int) -> str:
        """The level at which question ``index`` of a ``tier`` lesson is generated."""
        levels = self.tier_levels.get(tier)
        return levels[index % len(levels)] if levels else tier

    def option_count_for(self, domain: str) -> int:
        return self.option_count.get(domain, self.default_option_count)


# --------------------------------------------------------------------------- #
# Shared titles
# --------------------------------------------------------------------------- #
SKILL_TITLES = {
    "linear_equations": "Linear Equations", "linear_inequalities": "Linear Inequalities",
    "systems_of_equations": "Systems of Equations", "functions": "Functions",
    "quadratics": "Quadratics", "exponents_radicals": "Exponents & Radicals",
    "polynomials": "Polynomials", "ratios_percentages_units": "Percentages & Ratios",
    "proportions": "Proportions & Rates", "data_analysis": "Data Analysis",
    "statistics": "Statistics", "probability": "Probability",
    "area_volume": "Area & Volume", "circles": "Circles",
    "right_triangles": "Right Triangles", "trigonometry": "Trigonometry",
    "main_idea": "Main Idea", "inferences": "Inferences",
    "command_of_evidence": "Command of Evidence",
    "text_structure_purpose": "Text Structure & Purpose",
    "words_in_context": "Words in Context",
    "cross_text_connections": "Cross-Text Connections",
    "sentence_boundaries": "Sentence Boundaries",
    "subject_verb_agreement": "Subject-Verb Agreement",
    "punctuation": "Punctuation & Possessives", "pronouns": "Pronouns",
    "modifiers": "Modifier Placement", "transitions": "Transitions",
    "concision": "Concision", "rhetorical_synthesis": "Rhetorical Synthesis",
    "verb_tense": "Verb Tense & Form", "parallel_structure": "Parallel Structure",
    "pronoun_antecedent": "Pronoun-Antecedent Agreement",
    "quantitative_evidence": "Quantitative Evidence",
    "word_problems": "Linear Word Problems", "absolute_value": "Absolute Value",
    "exponential": "Exponential Growth", "two_way_tables": "Two-Way Tables",
    "scatterplots": "Scatterplots & Best Fit",
    # ACT-only
    "number_properties": "Number Properties", "coordinate_geometry": "Coordinate Geometry",
    "angles_polygons": "Angles & Polygons", "sequences": "Sequences",
    "logarithms": "Logarithms", "complex_numbers": "Complex Numbers",
    "usage_idioms": "Usage & Word Choice",
    "data_representation": "Reading Tables & Graphs",
    "trends_extrapolation": "Trends & Extrapolation",
    "experimental_design": "Experimental Design",
    "conflicting_viewpoints": "Conflicting Viewpoints",
    # Added to close blueprint gaps (see gaps_gen.py / precalc_gen.py)
    "nonlinear_equations": "Nonlinear Equations", "statistical_inference": "Inference from Data",
    "matrices_vectors": "Matrices & Vectors", "trig_functions": "Trig Functions & Triangle Laws",
}

ACT_TITLE_OVERRIDES = {
    "rhetorical_synthesis": "Writer's Goal",
    "cross_text_connections": "Comparing Passages",
    "command_of_evidence": "Supporting Details",
    "concision": "Concision, Precision & Tone",
}

# --------------------------------------------------------------------------- #
# SAT
# --------------------------------------------------------------------------- #
SAT_MATH = [
    SkillSpec("linear_equations"), SkillSpec("linear_inequalities"),
    SkillSpec("systems_of_equations"), SkillSpec("functions"),
    SkillSpec("quadratics"), SkillSpec("exponents_radicals"),
    SkillSpec("polynomials"), SkillSpec("ratios_percentages_units"),
    SkillSpec("proportions"), SkillSpec("data_analysis"),
    SkillSpec("statistics"), SkillSpec("probability"),
    SkillSpec("area_volume"),
    SkillSpec("circles", tiers=SMALL3, bank_per_tier=60, own_bank=True),
    SkillSpec("right_triangles", tiers=SMALL3, bank_per_tier=60, own_bank=True),
    SkillSpec("trigonometry", tiers=SMALL3, bank_per_tier=60, own_bank=True),
    SkillSpec("word_problems"), SkillSpec("absolute_value"),
    SkillSpec("exponential"), SkillSpec("two_way_tables"),
    SkillSpec("scatterplots"),
    # Blueprint gaps, appended with their own RNG so the rest of the bank is
    # unchanged: nonlinear equations (Advanced Math), inference (Problem-Solving
    # & Data Analysis) and lines/angles/triangles (Geometry).
    SkillSpec("nonlinear_equations", isolated=True),
    SkillSpec("statistical_inference", isolated=True, tiers=MID3),
    SkillSpec("angles_polygons", isolated=True),
]

# Transitions come from authored sentence pairs and passages, not from a
# combinatorial frame, so their bank is capped: a bank of 500 a tier would
# repeat each context many times over. Modifiers are capped a little, for the
# same reason, now that each tier carries fewer shared forms.
SAT_RW = [
    SkillSpec("main_idea", "reading", "main_idea", READ3),
    SkillSpec("inferences", "reading", "inference", READ3),
    SkillSpec("command_of_evidence", "reading", "evidence", READ3),
    SkillSpec("text_structure_purpose", "reading", "structure", READ3),
    SkillSpec("words_in_context", "reading", "wic", READ3),
    SkillSpec("cross_text_connections", "cross_text", None, READ3),
    SkillSpec("quantitative_evidence", tiers=CONV3),
    SkillSpec("sentence_boundaries", tiers=CONV3),
    SkillSpec("subject_verb_agreement", tiers=CONV3),
    SkillSpec("punctuation", tiers=CONV3),
    SkillSpec("pronouns", tiers=CONV3),
    SkillSpec("modifiers", tiers=MID3, bank_per_tier=400),
    SkillSpec("verb_tense", tiers=CONV3),
    SkillSpec("parallel_structure", tiers=CONV3),
    SkillSpec("pronoun_antecedent", tiers=CONV3),
    SkillSpec("transitions", tiers=MID3, bank_per_tier=150),
    SkillSpec("concision", "rw_pool", "concision", MID3),
    SkillSpec("rhetorical_synthesis", "rw_pool", "synthesis", SYN3),
]

SAT_PLAN = ExamPlan(
    exam_id="sat", exam_name="SAT", seed=20240614,
    skills=SAT_MATH + SAT_RW,
    domain_slug={"reading_writing": "rw", "math": "math"},
    skill_titles=SKILL_TITLES,
    bank_per_kind={"math": 260, "reading_writing": 500},
    short_texts=True,
    typed_slots={"math": (2, 7)},
    accept_body=typed_key_fits,
    suite=True,
    # On no list of the suite (Appendix B): quartiles, the mode, counting, diagonals of polygons and
    # absolute value inequalities. The ACT keeps them.
    out_of_scope={"st_quartiles": "emh", "pb_counting": "eh", "ap_diagonals": "emh", "ab_inequality": "emh",
                  "sg_two_spreads": "emh"},          # the PSAT 8/9's; st_spread and st_compare_tables ask it here
    left_out=re.compile(r"quartile|\bmode\b", re.IGNORECASE),
    # Circles, right triangles and trigonometry have a practice bank of 60 a tier from
    # their own stream (SkillSpec.own_bank): half of the test's Geometry and Trigonometry
    # questions come from them.
)

# --------------------------------------------------------------------------- #
# ACT
# --------------------------------------------------------------------------- #
ACT_ENGLISH = [
    SkillSpec("sentence_boundaries", tiers=CONV3),
    SkillSpec("subject_verb_agreement", tiers=CONV3),
    SkillSpec("punctuation", tiers=CONV3),
    SkillSpec("pronouns", tiers=CONV3),
    SkillSpec("modifiers", tiers=MID3),
    SkillSpec("verb_tense", tiers=CONV3),
    SkillSpec("parallel_structure", tiers=CONV3),
    SkillSpec("pronoun_antecedent", tiers=CONV3),
    SkillSpec("transitions", tiers=MID3, bank_per_tier=150),
    SkillSpec("rhetorical_synthesis", "rw_pool", "synthesis", SYN3),
    SkillSpec("concision", "rw_pool", "concision", MID3),
    SkillSpec("usage_idioms", tiers=CONV3),
]

ACT_MATH = [
    SkillSpec("number_properties"), SkillSpec("exponents_radicals"),
    SkillSpec("complex_numbers"),
    SkillSpec("linear_equations"), SkillSpec("linear_inequalities"),
    SkillSpec("systems_of_equations"), SkillSpec("word_problems"),
    SkillSpec("absolute_value"), SkillSpec("polynomials"),
    SkillSpec("functions"), SkillSpec("quadratics"), SkillSpec("exponential"),
    SkillSpec("sequences"), SkillSpec("logarithms"),
    SkillSpec("area_volume"), SkillSpec("circles", tiers=SMALL3, bank_per_tier=60, own_bank=True),
    SkillSpec("right_triangles", tiers=SMALL3, bank_per_tier=60, own_bank=True),
    SkillSpec("trigonometry", tiers=SMALL3, bank_per_tier=60, own_bank=True),
    SkillSpec("angles_polygons"), SkillSpec("coordinate_geometry"),
    SkillSpec("statistics"), SkillSpec("probability"), SkillSpec("data_analysis"),
    SkillSpec("two_way_tables"), SkillSpec("scatterplots"),
    SkillSpec("ratios_percentages_units"), SkillSpec("proportions"),
    # Blueprint gaps (own RNG, see SAT_MATH): rational/radical equations,
    # matrices and vectors, trig graphs and the laws of sines and cosines.
    SkillSpec("nonlinear_equations", isolated=True),
    SkillSpec("matrices_vectors", isolated=True),
    SkillSpec("trig_functions", isolated=True),
]

READ10: Tuple[Tier, ...] = (("easy", 20), ("medium", 20), ("hard", 20))  # ACT: 84 passages, 73 cross-text items

ACT_READING = [
    SkillSpec("main_idea", "reading", "main_idea", READ10),
    SkillSpec("inferences", "reading", "inference", READ10),
    SkillSpec("command_of_evidence", "reading", "evidence", READ10),
    SkillSpec("words_in_context", "reading", "wic", READ10),
    SkillSpec("text_structure_purpose", "reading", "structure", READ10),
    SkillSpec("cross_text_connections", "cross_text", None, READ10),
]

ACT_SCIENCE = [
    SkillSpec("data_representation", tiers=SCI3),
    SkillSpec("trends_extrapolation", tiers=SCI3),
    SkillSpec("experimental_design", tiers=SCI3),
    SkillSpec("conflicting_viewpoints", tiers=READ3, bank_per_tier=30),   # 129 written questions in all
]


def _is_fill_in(body: dict) -> bool:
    prompt = body.get("prompt", "")
    return prompt.count("___") == 1 and "\n\n" in prompt and bool(body.get("choices"))


def act_no_change(body: dict, domain: str, rng: random.Random) -> dict:
    """Rewrite an English fill-in item into the ACT's underlined-portion format.

    The blank is replaced by a bracketed candidate wording; choice A is always
    "NO CHANGE". A quarter of the time the shown wording is already correct
    (so NO CHANGE is the answer); otherwise a distractor is shown and the real
    answer sits among B–D. Items that are not blank-fillers are returned as is.
    """
    if domain != "english" or not _is_fill_in(body):
        return body
    text, _stem = body["prompt"].rsplit("\n\n", 1)
    choices = body["choices"]
    correct = next(c for c in choices if c["id"] == body["correct_choice"])
    distractors = [c for c in choices if c["id"] != body["correct_choice"]]
    if not distractors:
        return body
    show_correct = rng.random() < 0.25
    if show_correct:
        shown = correct
        rest = distractors[:3]
        first = {"text": "NO CHANGE",
                 "rationale": "Correct. The bracketed wording is already right: "
                              + correct["rationale"].removeprefix("Correct. ").removeprefix("Correct: ")}
        correct_text = "NO CHANGE"
    else:
        shown = rng.choice(distractors)
        rest = [correct] + [d for d in distractors if d is not shown][:2]
        rng.shuffle(rest)
        first = {"text": "NO CHANGE", "rationale": shown["rationale"]}
        correct_text = correct["text"]
    new_text = text.replace("___", f"[{shown['text']}]", 1)
    stem = rng.choice([
        "Which choice is the best version of the bracketed portion?",
        "What is the best way to write the bracketed portion?",
        "Which of the following is the best replacement for the bracketed portion?",
        "Choose the best version of the bracketed portion.",
    ])
    out = dict(body)
    out["prompt"] = f"{new_text}\n\n{stem} (Choose NO CHANGE if it is best as written.)"
    new_choices = [first] + [{"text": c["text"], "rationale": c["rationale"]} for c in rest]
    out["choices"] = [{"id": LETTERS[i], "text": c["text"], "rationale": c["rationale"]}
                      for i, c in enumerate(new_choices)]
    out["correct_choice"] = next(c["id"] for c in out["choices"] if c["text"] == correct_text)
    tags = [t for t in out.get("tags", []) if t != "act-no-change"]
    out["tags"] = tags + ["act-no-change"]
    return out


# The enhanced ACT has no "usage items testing idiomatic language" (Design Framework for the ACT
# Enhancements, R2519, February 2026, section 1.5.1.2.4): "capable of", "superior to" and the like.
ACT_DROPPED = {"ui_preposition", "ui_prep_passage", "ui_compare_prep"}


def _act_exclude(fn: Callable, domain: str) -> bool:
    # Grid-in (student-produced) families are SAT-only; the ACT is all MC.
    return bool(getattr(fn, "sat_only", False)) or getattr(fn, "__name__", "") in ACT_DROPPED


def _act_accept(body: dict, domain: str) -> bool:
    return body.get("question_type") != "student_produced"


ACT_PLAN = ExamPlan(
    exam_id="act", exam_name="ACT", seed=20250301,
    skills=ACT_ENGLISH + ACT_MATH + ACT_READING + ACT_SCIENCE,
    domain_slug={"english": "english", "math": "math", "reading": "reading",
                 "science": "science"},
    skill_titles={**SKILL_TITLES, **ACT_TITLE_OVERRIDES},
    # ACT Math has had four options, like the other sections, since the 2025 enhancements.
    bank_per_kind={"english": 200, "math": 160, "science": 150},
    transforms=[act_no_change],
    exclude_family=_act_exclude,
    accept_body=_act_accept,
    long_passage_sets=True,
    english_essays=True,
    science_sets=True,
)

# --------------------------------------------------------------------------- #
# PSAT/NMSQT (and PSAT 10), PSAT 8/9
# --------------------------------------------------------------------------- #
# The two younger tests have the SAT's sections, timing and question types, and what their own
# column of the assessment framework holds (docs/fact-checks/v320-psat.md). Their questions are
# their own (suite_split.py): none is also on the SAT or on the other PSAT. Math banks are sized
# so that each content domain has about its official share of the test's math questions.
READ_PSAT: Tuple[Tier, ...] = (("easy", 10), ("medium", 10), ("hard", 10))  # from the test's own hand-written texts
_AUTHORED = ("main_idea", "inferences", "command_of_evidence", "text_structure_purpose", "words_in_context",
             "cross_text_connections", "rhetorical_synthesis")


def _suite_skills(leave_out, bank):
    """The SAT's skills without some, each math skill with its own bank size."""
    out = []
    for s in SAT_PLAN.skills:
        if s.skill in leave_out:
            continue
        if s.skill in _AUTHORED:
            out.append(SkillSpec(s.skill, "authored", None, READ_PSAT))
        else:
            out.append(replace(s, bank_per_tier=bank.get(s.skill)))
    return out


def _sizes(**by_size):
    return {skill: int(n[1:]) for n, skills in by_size.items() for skill in skills.split()}


# Official domain shares, PSAT/NMSQT and PSAT 10: Algebra 35, Advanced Math 32.5, Problem-Solving
# and Data Analysis 20, Geometry and Trigonometry 12.5.
# Left out, by the test's own column in Appendix B of the framework: circles and radians, the evaluation
# of statistical claims, the sine and cosine of complementary angles, rational expressions, rational
# exponents and polynomials beyond the quadratic (all SAT only); and what no column has: Concision,
# quartiles, counting without a probability. Estimates from a sample and the reading of a margin of error are among the
# Statistics questions (psat_math.py). Absolute value belongs to Advanced Math on every test of the suite.
PSAT_PLAN = replace(
    SAT_PLAN, exam_id="psat", exam_name="PSAT", seed=20261213,
    skills=_suite_skills({"circles", "statistical_inference", "concision"}, _sizes(
        n95="linear_equations linear_inequalities systems_of_equations word_problems",
        n54="functions quadratics polynomials nonlinear_equations exponential",
        n30="absolute_value", n28="exponents_radicals",
        n18="ratios_percentages_units proportions data_analysis statistics probability two_way_tables scatterplots",
        n27="area_volume angles_polygons right_triangles trigonometry")),
    bank_per_kind={"math": 40, "reading_writing": 70},
    refile={"statistical_inference": "statistics"},
    out_of_scope={
        "tr_radians": "emh", "tr_complementary": "emh", "ap_diagonals": "emh", "pb_counting": "eh", "ab_inequality": "emh",
        "st_quartiles": "emh", "ne_expressions": "emh", "ne_quartic": "mh", "poly_divide": "emh", "poly_evaluate": "h",
        "ex_rewrite_radical": "h", "ex_evaluate": "h", "ex_gridin": "h", "ty_power_rule": "h",   # rational exponents
        # one step, or the medium question again: not a hard question on this test
        "le_two_step": "h", "sys_substitution": "h", "fn_evaluate": "h", "fn_gridin": "h", "poly_expand": "h",
        "av_gridin": "h", "rt_area_perimeter": "h", "pr_direct": "h", "wp_expression": "h", "ap_pairs": "h",
        "pb_gridin": "h",
        # suite_math.py: the unit circle, ratios from similar triangles and roots as exponents are the SAT's
        "tr_unit_circle": "emh", "tr_similar": "emh", "ex_which_form": "h", "sg_two_spreads": "emh",
    },
    left_out=re.compile(r"randomly assign|random assignment|radian|second random sample|quartile|\bmode\b|x⁴|\^\(1/|"
                        r"(sin|cos)\([^)]*\)° = (sin|cos)", re.IGNORECASE),
)

# The PSAT 8/9 is pitched at grades 8 and 9. Its tiers sit a step below the PSAT's: medium is half
# easy material, hard is two thirds medium, and the densest third of the reading passages is left
# out. Official shares: Algebra 42.5, Advanced Math 20, Problem-Solving and Data Analysis 25,
# Geometry 12.5. Left out besides the PSAT's own list: trigonometry, rational and radical equations,
# absolute value, estimates from a sample, predictions from a line of best fit,
# models that the student makes (an exponential function for a context, linear against exponential
# growth), graphs that are moved, the discriminant, equations and systems without a single solution,
# polynomials beyond the quadratic, similar triangles, special right triangles and angle theorems other
# than the angle sum of a triangle.
PSAT89_PLAN = replace(
    PSAT_PLAN, exam_id="psat89", exam_name="PSAT 8/9", seed=20261216,
    skills=_suite_skills({"circles", "statistical_inference", "concision", "trigonometry", "absolute_value",
                          "nonlinear_equations"}, _sizes(
        n100="linear_equations linear_inequalities systems_of_equations word_problems",
        n27="functions quadratics polynomials exponential", n12="exponents_radicals",
        n19="ratios_percentages_units proportions data_analysis statistics probability two_way_tables scatterplots",
        n45="area_volume angles_polygons")),
    skill_titles={**SKILL_TITLES, "exponents_radicals": "Exponents", "angles_polygons": "Angles & Triangles"},
    tier_levels={"medium": ("easy", "medium"), "hard": ("medium", "hard", "medium")},
    reading_ceiling=2 / 3,
    no_bank_skills=frozenset({"right_triangles"}),
    refile={"nonlinear_equations": "quadratics"},
    out_of_scope={
        "le_literal": "h",                          # some have a letter in a denominator; psat_math.pl_formula instead
        "fn_undefined": "emh", "ex_radicals": "emh", "ex_radical_ops": "emh", "ex_rewrite_radical": "emh",
        "ex_gridin": "mh", "ex_evaluate": "h", "ex_solve_exponential": "h", "ex_compound": "emh",
        "ex_model": "emh", "ex_identify_type": "emh", "ty_growth_exponent": "h", "ty_power_rule": "h",
        "poly_divide": "emh", "poly_evaluate": "h", "poly_zeros": "emh", "fn_compose_transform": "emh",
        "q_discriminant": "emh", "sys_dependent": "emh", "sys_solution_count": "emh",
        "st_spread": "mh", "st_compare_tables": "emh", "st_quartiles": "emh",
        "pb_compound": "mh", "pb_counting": "emh", "pb_expected": "h", "pb_geometric": "h",
        "tw_fraction_percent": "h", "sp_predict": "emh", "sp_residual": "emh", "sp_gridin": "emh",
        "sp_association": "h", "sp_outlier_point": "mh", "sp_line_from_points": "h",
        "pr_similar": "mh", "pr_shadow": "emh",
        "ap_transversal": "emh", "ap_polygon": "emh", "ap_diagonals": "emh", "ap_pairs": "h",
        "rt_special": "emh", "rt_similar": "emh", "rt_diagonal": "m",
        "ty_fit_context": "emh",                    # typed_gen.py: a prediction from a line of best fit
        # suite_math.py
        "le_solution_count": "emh", "sg_region": "mh", "li_table": "emh", "sg_parabola": "h", "sg_height": "mh", "q_which_form": "emh",
        "sg_curve": "emh", "sg_exponential": "h", "ex_which_form": "emh", "sg_scatter_fit": "h", "an_congruent": "emh",
    },
    left_out=re.compile(r"margin of error|randomly assign|random assignment|radian|random sample|quartile|\bmode\b|"
                        r"(?<!± )√|"
                        r"no solution|infinitely many|real solution|discriminant|similar|parallel lines|translated|"
                        r"\b(sin|cos|tan)\b|\bpredict", re.IGNORECASE),
)

PLANS = {"sat": SAT_PLAN, "psat": PSAT_PLAN, "psat89": PSAT89_PLAN, "act": ACT_PLAN}

# AP courses are described in ap_exams.py (imported last: it needs the classes above).
from .ap_exams import AP_PLANS  # noqa: E402

PLANS.update(AP_PLANS)
