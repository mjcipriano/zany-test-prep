"""The AP course catalog: one :class:`Course` per exam, and the ExamPlan,
exam.yaml and skills.yaml derived from it.

Each AP exam is a single domain whose *sections* are the course's units; the
app shows the units as sub-headings on the path. Only the multiple-choice
section is modelled (the app cannot grade free-response answers), so the
practice test mirrors Section I and the 1–5 score is an estimate from
multiple choice alone.

``python tools/scaffold_exams.py`` writes content/exams/<id>/skills.yaml (and
exam.yaml when it does not exist yet) from this file.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from .exam_plans import ExamPlan, SkillSpec, SKILL_TITLES, _act_accept, _act_exclude

AP3 = (("easy", 12), ("medium", 12), ("hard", 12))

AP_TITLES = {
    "limits_continuity": "Limits & Continuity", "derivative_basics": "Derivative Rules",
    "derivative_composite": "Chain Rule & Implicit Differentiation",
    "derivative_context": "Derivatives in Context", "derivative_analysis": "Analysing Functions",
    "integration": "Integrals & the Fundamental Theorem", "differential_equations": "Differential Equations",
    "integration_applications": "Applications of Integration",
    "advanced_integration": "Further Integration", "parametric_polar_vector": "Parametric, Polar & Vectors",
    "infinite_series": "Infinite Series",
    "rates_of_change": "Rates of Change", "rational_functions": "Polynomial & Rational Functions",
    "function_composition_inverses": "Composition & Inverses", "trig_functions": "Trigonometric Functions",
    "trig_equations_identities": "Trig Equations & Identities", "polar_functions": "Polar Functions",
    "nonlinear_equations": "Nonlinear Equations", "statistical_inference": "Inference from Data",
    "matrices_vectors": "Matrices & Vectors",
}


@dataclass(frozen=True)
class Course:
    id: str
    name: str            # short name (chips, buttons)
    display: str         # full course name
    tagline: str
    seed: int
    domain: Tuple[str, str]                       # (id, name)
    slug: str                                     # short domain slug for file names
    units: List[Tuple[str, str, List[str]]]       # (section id, name, skill ids)
    modules: List[Tuple[str, int, int]]           # (name, questions, minutes)
    intro: str
    bank_per_tier: int = 40
    owner: str = "College Board"
    numeric: bool = True     # answers are mostly numbers/expressions (skip the length-tell check)
    titles: Dict[str, str] = field(default_factory=dict)

    @property
    def skills(self) -> List[str]:
        return [s for _, _, skills in self.units for s in skills]

    def plan(self) -> ExamPlan:
        return ExamPlan(
            exam_id=self.id, exam_name=self.name, seed=self.seed,
            skills=[SkillSpec(s, tiers=AP3) for s in self.skills],
            domain_slug={self.domain[0]: self.slug},
            skill_titles={**SKILL_TITLES, **AP_TITLES, **self.titles},
            bank_per_kind={self.domain[0]: self.bank_per_tier},
            exclude_family=_act_exclude, accept_body=_act_accept,   # multiple choice only
            full_signatures=True,
        )

    def exam_yaml(self) -> dict:
        d = self.domain[0]
        return {
            "exam_id": self.id, "exam_name": self.name, "display_name": self.display,
            "tagline": self.tagline, "enabled": True, "content_version": "1.0.0",
            "description": (f"Original, AP-style multiple-choice practice for {self.display}, organised by the "
                            f"course's units. All content is original and contains no copyrighted {self.owner} "
                            f"material. Free-response questions are not included."),
            "domains": [d],
            "difficulties": ["easy", "medium", "hard"],
            "question_types": ["multiple_choice", "data_interpretation", "multi_step_math", "passage_reading"],
            "timed_test": {"intro": self.intro,
                           "modules": [{"name": n, "domain": d, "count": c, "minutes": mins}
                                       for n, c, mins in self.modules]},
            "validation": {"min_lessons": 3 * len(self.skills), "min_questions": 36 * len(self.skills),
                           "min_per_domain": {d: 36 * len(self.skills)},
                           **({"numeric_domains": [d]} if self.numeric else {})},
            "scoring": {"type": "ap_5", "composite_label": "Estimated AP score"},
        }


_CALC_AB_UNITS = [
    ("limits", "Unit 1 · Limits & Continuity", ["limits_continuity"]),
    ("differentiation_basics", "Unit 2 · Differentiation: Definition & Rules", ["derivative_basics"]),
    ("differentiation_composite", "Unit 3 · Composite, Implicit & Inverse Functions", ["derivative_composite"]),
    ("differentiation_context", "Unit 4 · Contextual Applications", ["derivative_context"]),
    ("differentiation_analysis", "Unit 5 · Analytical Applications", ["derivative_analysis"]),
    ("integration", "Unit 6 · Integration & Accumulation", ["integration"]),
    ("differential_equations", "Unit 7 · Differential Equations", ["differential_equations"]),
    ("integration_applications", "Unit 8 · Applications of Integration", ["integration_applications"]),
]
_CALC_MODULES = [("Section I, Part A · no calculator", 30, 60), ("Section I, Part B · calculator", 15, 45)]
_CALC_INTRO = ("This mirrors the multiple-choice section of the exam: Part A (30 questions, 60 minutes, no "
               "calculator) and Part B (15 questions, 45 minutes, calculator allowed). The free-response section "
               "is not included.\n")

COURSES = [
    Course("apcalcab", "AP Calc AB", "AP Calculus AB", "Limits, derivatives & integrals", 20261201,
           ("calculus", "Calculus AB"), "calc", _CALC_AB_UNITS, _CALC_MODULES, _CALC_INTRO),
    Course("apcalcbc", "AP Calc BC", "AP Calculus BC", "Everything in AB, plus series & more", 20261202,
           ("calculus", "Calculus BC"), "calc",
           _CALC_AB_UNITS[:6] + [
               ("integration_bc", "Units 6–7 · Further Integration (BC)", ["advanced_integration"])]
           + _CALC_AB_UNITS[6:] + [
               ("parametric_polar", "Unit 9 · Parametric, Polar & Vector Functions", ["parametric_polar_vector"]),
               ("series", "Unit 10 · Infinite Sequences & Series", ["infinite_series"])],
           _CALC_MODULES, _CALC_INTRO),
    Course("apprecalc", "AP Precalc", "AP Precalculus", "Functions: polynomial to polar", 20261203,
           ("precalculus", "Precalculus"), "precalc",
           [("polynomial_rational", "Unit 1 · Polynomial & Rational Functions",
             ["rates_of_change", "polynomials", "rational_functions"]),
            ("exponential_logarithmic", "Unit 2 · Exponential & Logarithmic Functions",
             ["sequences", "exponential", "logarithms", "function_composition_inverses"]),
            ("trigonometric_polar", "Unit 3 · Trigonometric & Polar Functions",
             ["trig_functions", "trig_equations_identities", "polar_functions"])],
           [("Section I, Part A · no calculator", 28, 80), ("Section I, Part B · calculator", 12, 40)],
           "This mirrors the multiple-choice section of the exam: Part A (28 questions, 80 minutes, no calculator) "
           "and Part B (12 questions, 40 minutes, graphing calculator). The free-response section is not included.\n",
           titles={"polynomials": "Polynomial Algebra", "exponential": "Exponential Functions",
                   "sequences": "Sequences", "logarithms": "Logarithms"}),
]

AP_PLANS = {c.id: c.plan() for c in COURSES}
