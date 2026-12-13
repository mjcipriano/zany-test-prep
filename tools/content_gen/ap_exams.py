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
    "kinematics": "Motion in One & Two Dimensions", "forces_dynamics": "Forces & Newton's Laws",
    "work_energy_power": "Work & Energy Conservation", "linear_momentum": "Impulse & Collisions",
    "torque_rotation": "Torque & Rotation", "rotational_energy_momentum": "Rotational Energy & Angular Momentum",
    "oscillations": "Simple Harmonic Motion", "fluids": "Pressure, Buoyancy & Flow",
    "atomic_structure": "Moles, Electrons & Periodic Trends", "bonding_structure": "Bonds, Lewis Structures & VSEPR",
    "intermolecular_forces": "Intermolecular Forces", "gases_solutions": "Gases, Solutions & Spectroscopy",
    "chemical_reactions": "Stoichiometry & Reaction Types", "kinetics": "Rate Laws & Mechanisms",
    "thermochemistry": "Heat, Enthalpy & Hess's Law", "chemical_equilibrium": "K, Q & Le Châtelier",
    "acids_bases": "pH, Buffers & Titrations", "thermodynamics_electrochemistry": "Free Energy & Cells",
    "apush_period_1": "Native Societies & European Contact",
    "apush_period_2": "Colonial America",
    "apush_period_3": "Revolution & the New Republic",
    "apush_period_4": "Democracy, Markets & Reform",
    "apush_period_5": "Expansion, Civil War & Reconstruction",
    "apush_period_6": "The Gilded Age",
    "apush_period_7": "Reform, Depression & World Wars",
    "apush_period_8": "Cold War & Civil Rights",
    "apush_period_9": "Conservatism & Globalization",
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
    stems: bool = False      # de-duplicate on the question stem (table-driven families)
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
            full_signatures=True, stem_signatures=self.stems,
        )

    def exam_yaml(self) -> dict:
        d = self.domain[0]
        return {
            "exam_id": self.id, "exam_name": self.name, "display_name": self.display,
            "tagline": self.tagline, "enabled": True, "content_version": "1.0.0", "unit_headings": True,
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
# Section I as it runs from the May 2027 exams on (29 + 13 questions; before
# that it was 30 + 15 for Calculus and 28 + 12 for Precalculus).
_CALC_MODULES = [("Section I, Part A · no calculator", 29, 62), ("Section I, Part B · calculator", 13, 38)]
_CALC_INTRO = ("This mirrors the multiple-choice section of the exam: Part A (29 questions, 62 minutes, no "
               "calculator) and Part B (13 questions, 38 minutes, graphing calculator). The free-response "
               "section is not included.\n")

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
           [("Section I, Part A · no calculator", 29, 65), ("Section I, Part B · calculator", 13, 40)],
           "This mirrors the multiple-choice section of the exam: Part A (29 questions, 65 minutes, no calculator) "
           "and Part B (13 questions, 40 minutes, graphing calculator). The free-response section is not included.\n",
           titles={"polynomials": "Polynomial Algebra", "exponential": "Exponential Functions",
                   "sequences": "Sequences", "logarithms": "Logarithms"}),
    Course("apphysics1", "AP Physics 1", "AP Physics 1: Algebra-Based", "Mechanics, rotation & fluids", 20261204,
           ("physics", "Physics 1"), "phys",
           [("kinematics", "Unit 1 · Kinematics", ["kinematics"]),
            ("dynamics", "Unit 2 · Force & Translational Dynamics", ["forces_dynamics"]),
            ("energy", "Unit 3 · Work, Energy & Power", ["work_energy_power"]),
            ("momentum", "Unit 4 · Linear Momentum", ["linear_momentum"]),
            ("torque", "Unit 5 · Torque & Rotational Dynamics", ["torque_rotation"]),
            ("rotating_systems", "Unit 6 · Energy & Momentum of Rotating Systems", ["rotational_energy_momentum"]),
            ("oscillations", "Unit 7 · Oscillations", ["oscillations"]),
            ("fluids", "Unit 8 · Fluids", ["fluids"])],
           # 42 questions in 85 minutes from the May 2027 exam on (40 in 80 before).
           [("Section I · Multiple choice", 42, 85)],
           "This mirrors the multiple-choice section of the exam: 42 questions in 85 minutes, calculator allowed. "
           "The free-response section is not included.\n", bank_per_tier=24, stems=True),
    Course("apchem", "AP Chem", "AP Chemistry", "Atoms to electrochemistry", 20261205,
           ("chemistry", "Chemistry"), "chem",
           [("atomic_structure", "Unit 1 · Atomic Structure & Properties", ["atomic_structure"]),
            ("compound_structure", "Unit 2 · Compound Structure & Properties", ["bonding_structure"]),
            ("substances_mixtures", "Unit 3 · Properties of Substances & Mixtures",
             ["intermolecular_forces", "gases_solutions"]),
            ("reactions", "Unit 4 · Chemical Reactions", ["chemical_reactions"]),
            ("kinetics", "Unit 5 · Kinetics", ["kinetics"]),
            ("thermochemistry", "Unit 6 · Thermochemistry", ["thermochemistry"]),
            ("equilibrium", "Unit 7 · Equilibrium", ["chemical_equilibrium"]),
            ("acids_bases", "Unit 8 · Acids & Bases", ["acids_bases"]),
            ("thermodynamics", "Unit 9 · Thermodynamics & Electrochemistry", ["thermodynamics_electrochemistry"])],
           [("Section I · Multiple choice", 60, 90)],
           "This mirrors the multiple-choice section of the exam: 60 questions in 90 minutes, calculator allowed. "
           "Any constants or molar masses a question needs are given in it. The free-response section is not "
           "included.\n", bank_per_tier=24, stems=True, numeric=False),
    Course("apush", "APUSH", "AP U.S. History", "1491 to the present, period by period", 20261206,
           ("us_history", "U.S. History"), "ush",
           [("period_1", "Period 1 · 1491–1607", ["apush_period_1"]),
            ("period_2", "Period 2 · 1607–1754", ["apush_period_2"]),
            ("period_3", "Period 3 · 1754–1800", ["apush_period_3"]),
            ("period_4", "Period 4 · 1800–1848", ["apush_period_4"]),
            ("period_5", "Period 5 · 1844–1877", ["apush_period_5"]),
            ("period_6", "Period 6 · 1865–1898", ["apush_period_6"]),
            ("period_7", "Period 7 · 1890–1945", ["apush_period_7"]),
            ("period_8", "Period 8 · 1945–1980", ["apush_period_8"]),
            ("period_9", "Period 9 · 1980–present", ["apush_period_9"])],
           [("Section I, Part A · Multiple choice", 55, 55)],
           "This mirrors the timing of the multiple-choice part of the exam: 55 questions in 55 minutes. Questions "
           "test causes, effects, chronology and short source passages; the real exam ties every question to a "
           "source. The short-answer and essay parts are not included.\n",
           bank_per_tier=10, stems=True, numeric=False),
]

AP_PLANS = {c.id: c.plan() for c in COURSES}
