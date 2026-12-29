"""The AP course catalog: one :class:`Course` per exam, and the ExamPlan,
exam.yaml and skills.yaml derived from it.

Each AP exam is a single domain whose *sections* are the course's units; the
app shows the units as sub-headings on the path. The practice test mirrors the
multiple-choice section, and the 1–5 score is an estimate from it alone: the app
cannot grade writing, so free-response tasks (free_response.py) are practiced
separately and scored by the student with a guide.

``python tools/scaffold_exams.py`` writes content/exams/<id>/skills.yaml (and
exam.yaml when it does not exist yet) from this file.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from .exam_plans import ExamPlan, SkillSpec, SKILL_TITLES, _act_accept, _act_exclude

AP3 = (("easy", 12), ("medium", 12), ("hard", 12))

AP_TITLES = {
    "limits_estimating": "Limits from Tables & One-Sided Limits", "limits_algebraic": "Evaluating Limits Algebraically",
    "continuity": "Continuity & the IVT", "limits_infinity": "Infinite Limits & Asymptotes",
    "derivative_definition": "Defining the Derivative", "derivative_rules": "Derivative Rules",
    "chain_rule": "The Chain Rule", "implicit_inverse": "Implicit, Inverse & Higher-Order Derivatives",
    "motion_rates": "Motion & Rates of Change", "related_rates": "Related Rates",
    "linearization_lhopital": "Linearization & L'Hôpital's Rule",
    "mvt_extrema": "Mean Value Theorem & Extreme Values",
    "curve_analysis": "Concavity, Curve Sketching & Optimization",
    "riemann_accumulation": "Riemann Sums & Accumulation",
    "fundamental_theorem": "The Fundamental Theorem of Calculus",
    "substitution": "Substitution & Standard Antiderivatives",
    "slope_fields_modeling": "Modeling & Slope Fields",
    "separable_equations": "Separable Equations & Exponential Models",
    "average_value_motion": "Average Value, Motion & Accumulation", "integral_area_volume": "Area & Volume by Integration",
    "integration_techniques": "Parts, Partial Fractions & Improper Integrals",
    "euler_logistic_arc": "Euler's Method, Logistic Growth & Arc Length",
    "parametric_vector": "Parametric & Vector-Valued Functions", "polar_calculus": "Polar Curves",
    "series_convergence": "Convergence Tests", "power_series": "Taylor & Power Series",
    "rates_of_change": "Rates of Change", "function_models": "Transformations & Function Models",
    "rational_asymptotes": "Rational Functions: Asymptotes & End Behavior",
    "rational_zeros": "Rational Functions: Zeros, Holes & Inequalities",
    "exp_log_models": "Exponential & Log Equations and Models",
    "unit_circle_trig": "The Unit Circle & Radians",
    "sinusoidal_functions": "Sinusoidal & Tangent Functions",
    "inverse_trig_equations": "Inverse Trig & Trig Equations", "trig_identities": "Trigonometric Identities",
    "function_composition_inverses": "Composition & Inverses", "trig_functions": "Trigonometric Functions",
    "polar_functions": "Polar Functions",
    "nonlinear_equations": "Nonlinear Equations", "statistical_inference": "Inference from Data",
    "matrices_vectors": "Matrices & Vectors",
    "motion_1d": "Motion in One Dimension", "motion_2d": "Vectors & Projectile Motion",
    "newtons_laws": "Newton's Laws & Systems", "friction_inclines": "Friction, Inclines & Springs",
    "circular_gravity": "Circular Motion & Gravitation",
    "work_power": "Work, Kinetic Energy & Power", "energy_conservation": "Potential Energy & Conservation",
    "impulse_momentum": "Impulse & Momentum", "collisions": "Collisions & Center of Mass",
    "torque_equilibrium": "Torque & Equilibrium", "rotational_dynamics": "Rotational Kinematics & Dynamics",
    "rotational_energy": "Rotational Kinetic Energy & Rolling", "angular_momentum_orbits": "Angular Momentum & Orbits",
    "shm_period": "Periods of Springs & Pendulums", "shm_energy": "Energy & Motion in SHM",
    "pressure_buoyancy": "Pressure & Buoyancy", "fluid_flow": "Fluid Flow: Continuity & Bernoulli",
    "moles_formulas": "Moles, Isotopes & Formulas", "atomic_structure_trends": "Electrons, Ions & Periodic Trends",
    "bonding_solids": "Bonding & Properties of Solids", "lewis_vsepr": "Lewis Structures, Resonance & VSEPR",
    "intermolecular_forces": "Intermolecular Forces", "gases": "Gases & Kinetic Molecular Theory",
    "solutions_spectroscopy": "Solutions, Solubility & Spectroscopy",
    "stoichiometry": "Stoichiometry, Balancing & Yield", "reaction_types": "Precipitation, Net Ionic & Redox",
    "rate_laws": "Rate Laws & Half-Life", "mechanisms_energy": "Mechanisms & Energy Profiles",
    "calorimetry": "Heat, Calorimetry & Phase Changes", "enthalpy": "Enthalpy of Reaction",
    "equilibrium_constants": "Equilibrium Constants & Q", "equilibrium_shifts": "Le Châtelier & Solubility",
    "ph_weak_acids": "pH, Strong & Weak Acids", "buffers_titrations": "Buffers, Titrations & Salts",
    "entropy_free_energy": "Entropy & Free Energy", "electrochemistry": "Electrochemistry",
    "apush_period_1": "Native Societies & European Contact",
    "apush_p2_founding": "Founding the Colonies", "apush_p2_society": "Colonial Society & Conflict",
    "apush_p3_independence": "The Road to Independence", "apush_p3_republic": "Building the Republic",
    "apush_p4_early_republic": "The Early Republic", "apush_p4_jacksonian": "Jacksonian America & Reform",
    "apush_p5_sectional_crisis": "Expansion & Sectional Crisis", "apush_p5_civil_war": "Civil War & Reconstruction",
    "apush_p6_industry_labor": "Industry, Labor & the West", "apush_p6_politics_reform": "Politics, Immigration & Reform",
    "apush_p7_progressive_era": "Progressivism, Empire & the 1920s",
    "apush_p7_depression_war": "Depression, New Deal & World War II",
    "apush_p8_cold_war": "Cold War America", "apush_p8_rights_reform": "Civil Rights & Liberal Reform",
    "apush_period_9": "Conservatism & Globalization",
}


# The official weight of each unit in the multiple-choice section, as the midpoint of the
# range the course description gives (read December 2026 for the May 2027 exams; see
# docs/gaps/<id>.md for the pages). The practice test is dealt in these proportions
# (TestModule.shares in the app), whatever number of questions each unit has in the bank.
# The two English courses are dealt by passage set and have no entry.
UNIT_WEIGHTS = {
    "apbio": {"bio_u1": 9.5, "bio_u2": 11.5, "bio_u3": 14, "bio_u4": 12.5, "bio_u5": 9.5, "bio_u6": 14, "bio_u7": 16.5,
              "bio_u8": 12.5},
    "apcalcab": {"limits": 12.5, "differentiation_basics": 12.5, "differentiation_composite": 7.5,
                 "differentiation_context": 12.5, "differentiation_analysis": 17.5, "integration": 17.5,
                 "differential_equations": 7.5, "integration_applications": 12.5},
    "apcalcbc": {"limits": 7.5, "differentiation_basics": 7.5, "differentiation_composite": 7.5,
                 "differentiation_context": 7.5, "differentiation_analysis": 12.5, "integration": 17.5,
                 "differential_equations": 7.5, "integration_applications": 7.5, "parametric_polar": 12.5, "series": 17.5},
    "apchem": {"atomic_structure": 8, "compound_structure": 8, "substances_mixtures": 20, "reactions": 8, "kinetics": 8,
               "thermochemistry": 8, "equilibrium": 8, "acids_bases": 13, "thermodynamics": 8},
    "apcsp": {"csp_u1": 11.5, "csp_u2": 19.5, "csp_u3": 32.5, "csp_u4": 13, "csp_u5": 23.5},
    "apes": {"env_u1": 7, "env_u2": 7, "env_u3": 12.5, "env_u4": 12.5, "env_u5": 12.5, "env_u6": 12.5, "env_u7": 8.5,
             "env_u8": 8.5, "env_u9": 17.5},
    "apeuro": {f"eu_u{n}": 12.5 for n in range(1, 10)},
    "apgov": {"gov_u1": 18.5, "gov_u2": 30.5, "gov_u3": 15.5, "gov_u4": 12.5, "gov_u5": 23.5},
    "aphug": {"hug_u1": 9, **{f"hug_u{n}": 14.5 for n in range(2, 8)}},
    "apmacro": {"mac_u1": 7.5, "mac_u2": 14.5, "mac_u3": 22, "mac_u4": 20.5, "mac_u5": 25, "mac_u6": 11.5},
    "apmicro": {"mic_u1": 13.5, "mic_u2": 22.5, "mic_u3": 23.5, "mic_u4": 18.5, "mic_u5": 11.5, "mic_u6": 10.5},
    "apphysics1": {"kinematics": 12.5, "dynamics": 20.5, "energy": 20.5, "momentum": 12.5, "torque": 12.5,
                   "rotating_systems": 6.5, "oscillations": 6.5, "fluids": 12.5},
    "apprecalc": {"polynomial_rational": 35, "exponential_logarithmic": 32.5, "trigonometric_polar": 32.5},
    "appsych": {f"psy_u{n}": 20 for n in range(1, 6)},
    "apstats": {"stat_u1": 25, "stat_u2": 20, "stat_u3": 20, "stat_u4": 15, "stat_u5": 15},
    "apush": {"period_1": 5, "period_2": 7, **{f"period_{n}": 13.5 for n in range(3, 9)}, "period_9": 5},
    "apworld": {"wh_u1": 9, "wh_u2": 9, "wh_u3": 13.5, "wh_u4": 13.5, "wh_u5": 13.5, "wh_u6": 13.5, "wh_u7": 9,
                "wh_u8": 9, "wh_u9": 9},
}


# Courses whose multiple choice has five answer choices in May 2027: their course descriptions and overviews
# of 2026 print A to E, and College Board's list of changes records a cut to four for the two English courses
# only (docs/fact-checks/v321-aphug.md, v321-apmacro.md). All others have four.
FIVE_CHOICES = frozenset({"aphug", "apmacro", "apmicro"})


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
    modules: List[tuple]                          # (name, questions, minutes[, {"sets": [...], "quotas": [...]}])
    intro: str
    bank_per_tier: int = 40
    owner: str = "College Board"
    stems: bool = False      # de-duplicate on the question stem (table-driven families)
    numeric: bool = True     # answers are mostly numbers/expressions (skip the length-tell check)
    titles: Dict[str, str] = field(default_factory=dict)
    # Per-skill overrides, for topics whose questions are written by hand and so
    # come in a fixed number: lesson sizes by tier, and practice-bank size.
    tiers: Dict[str, tuple] = field(default_factory=dict)
    bank: Dict[str, int] = field(default_factory=dict)
    # Skills whose questions and lesson come from another key of FAMILIES and TEACHING, because an
    # exam that shares the skill's name asks for other things (sums of sequences: the ACT only).
    sources: Dict[str, str] = field(default_factory=dict)

    @property
    def choices(self) -> int:
        return 5 if self.id in FIVE_CHOICES else 4

    @property
    def skills(self) -> List[str]:
        return [s for _, _, skills in self.units for s in skills]

    def plan(self) -> ExamPlan:
        return ExamPlan(
            exam_id=self.id, exam_name=self.name, seed=self.seed,
            skills=[SkillSpec(s, source=self.sources.get(s), tiers=self.tiers.get(s, AP3), bank_per_tier=self.bank.get(s))
                    for s in self.skills],
            domain_slug={self.domain[0]: self.slug},
            skill_titles={**SKILL_TITLES, **AP_TITLES, **self.titles},
            bank_per_kind={self.domain[0]: self.bank_per_tier},
            exclude_family=_act_exclude, accept_body=_act_accept,   # multiple choice only
            full_signatures=True, stem_signatures=self.stems, default_option_count=self.choices,
        )

    def exam_yaml(self) -> dict:
        d = self.domain[0]
        questions = sum(n for s in self.skills for _, n in self.tiers.get(s, AP3))
        return {
            "exam_id": self.id, "exam_name": self.name, "display_name": self.display,
            "tagline": self.tagline, "enabled": True, "content_version": "1.0.0", "unit_headings": True,
            "description": (f"Original, AP-style multiple-choice practice for {self.display}, organized by the "
                            f"course's units. All content is original and contains no copyrighted {self.owner} "
                            f"material. Free-response tasks are practiced separately and scored by "
                            f"the student with a guide."),
            "domains": [d],
            "difficulties": ["easy", "medium", "hard"],
            "question_types": ["multiple_choice", "data_interpretation", "multi_step_math", "passage_reading"],
            "timed_test": {"intro": self.intro,
                           "modules": [{"name": m[0], "domain": d, "count": m[1], "minutes": m[2],
                                        **(m[3] if len(m) > 3 else {}),
                                        **({"shares": UNIT_WEIGHTS[self.id]} if self.id in UNIT_WEIGHTS else {})}
                                       for m in self.modules]},
            "validation": {"min_lessons": 3 * len(self.skills), "min_questions": questions,
                           "min_per_domain": {d: questions},
                           **({"choices": self.choices} if self.choices != 4 else {}),
                           **({"numeric_domains": [d]} if self.numeric else {})},
            "scoring": {"type": "ap_5", "composite_label": "Estimated AP score"},
        }


# Each unit lists the topic-level skills a class works through in order.
_CALC_U1_5 = [
    ("limits", "Unit 1 · Limits & Continuity",
     ["limits_estimating", "limits_algebraic", "continuity", "limits_infinity"]),
    ("differentiation_basics", "Unit 2 · Differentiation: Definition & Rules",
     ["derivative_definition", "derivative_rules"]),
    ("differentiation_composite", "Unit 3 · Composite, Implicit & Inverse Functions",
     ["chain_rule", "implicit_inverse"]),
    ("differentiation_context", "Unit 4 · Contextual Applications",
     ["motion_rates", "related_rates", "linearization_lhopital"]),
    ("differentiation_analysis", "Unit 5 · Analytical Applications", ["mvt_extrema", "curve_analysis"]),
]
_INTEGRATION = ["riemann_accumulation", "fundamental_theorem", "substitution"]
_DIFF_EQ = ["slope_fields_modeling", "separable_equations"]
_APPLICATIONS = ["average_value_motion", "integral_area_volume"]
_CALC_AB_UNITS = _CALC_U1_5 + [
    ("integration", "Unit 6 · Integration & Accumulation", _INTEGRATION),
    ("differential_equations", "Unit 7 · Differential Equations", _DIFF_EQ),
    ("integration_applications", "Unit 8 · Applications of Integration", _APPLICATIONS),
]
_CALC_BC_UNITS = _CALC_U1_5 + [
    ("integration", "Unit 6 · Integration & Accumulation", _INTEGRATION + ["integration_techniques"]),
    ("differential_equations", "Unit 7 · Differential Equations", _DIFF_EQ + ["euler_logistic_arc"]),
    ("integration_applications", "Unit 8 · Applications of Integration", _APPLICATIONS),
    ("parametric_polar", "Unit 9 · Parametric, Polar & Vector Functions", ["parametric_vector", "polar_calculus"]),
    ("series", "Unit 10 · Infinite Sequences & Series", ["series_convergence", "power_series"]),
]
# Section I as it runs from the May 2027 exams on (29 + 13 questions; before
# that it was 30 + 15 for Calculus and 28 + 12 for Precalculus).
_CALC_MODULES = [("Section I, Part A · no calculator", 29, 62, {"quotas": [{"tag": "multistep", "count": 5}]}), ("Section I, Part B · calculator", 13, 38, {"quotas": [{"tag": "multistep", "count": 2}]})]
_CALC_INTRO = ("This mirrors the multiple-choice section of the exam: Part A (29 questions, 62 minutes, no "
               "calculator) and Part B (13 questions, 38 minutes, graphing calculator). The last five questions of Part A and the "
               "last two of Part B take several steps. Free-response tasks are practiced separately, from the home screen.\n")

COURSES = [
    Course("apcalcab", "AP Calc AB", "AP Calculus AB", "Limits, derivatives & integrals", 20261201,
           ("calculus", "Calculus AB"), "calc", _CALC_AB_UNITS, _CALC_MODULES, _CALC_INTRO,
           bank_per_tier=20),
    Course("apcalcbc", "AP Calc BC", "AP Calculus BC", "Everything in AB, plus series & more", 20261202,
           ("calculus", "Calculus BC"), "calc",
           _CALC_BC_UNITS, _CALC_MODULES, _CALC_INTRO, bank_per_tier=20),
    Course("apprecalc", "AP Precalc", "AP Precalculus", "Functions: polynomial to polar", 20261203,
           ("precalculus", "Precalculus"), "precalc",
           [("polynomial_rational", "Unit 1 · Polynomial & Rational Functions",
             ["rates_of_change", "polynomials", "function_models", "rational_asymptotes", "rational_zeros"]),
            ("exponential_logarithmic", "Unit 2 · Exponential & Logarithmic Functions",
             ["sequences", "exponential", "logarithms", "function_composition_inverses", "exp_log_models"]),
            ("trigonometric_polar", "Unit 3 · Trigonometric & Polar Functions",
             ["unit_circle_trig", "sinusoidal_functions", "inverse_trig_equations", "trig_identities",
              "polar_functions"])],
           # "Only some of the Part B questions require the use of the graphing calculator" (course description, page 128).
           # A count of 0 keeps the questions that need one out of Part A.
           [("Section I, Part A · no calculator", 29, 65, {"quotas": [{"tag": "calculator", "count": 0}, {"tag": "multistep", "count": 5}]}),
            ("Section I, Part B · calculator", 13, 40, {"quotas": [{"tag": "calculator", "count": 5}, {"tag": "multistep", "count": 2}]})],
           "This mirrors the multiple-choice section of the exam: Part A (29 questions, 65 minutes, no calculator) "
           "and Part B (13 questions, 40 minutes). Have your own graphing calculator ready for Part B, set to radians: five of its "
           "questions need it. The last five questions of Part A and the last two of "
           "Part B take several steps. Free-response tasks are practiced separately, from the home screen.\n",
           bank_per_tier=24, stems=True,
           bank={"rates_of_change": 34, "polynomials": 30, "function_models": 34, "logarithms": 30, "exp_log_models": 34, "sinusoidal_functions": 42, "polar_functions": 32},
           titles={"polynomials": "Polynomial Functions", "exponential": "Exponential Functions",
                   "sequences": "Sequences", "logarithms": "Logarithmic Functions"},
           # The SAT's and the ACT's questions under these names are algebra the course assumes (precalc_core.py).
           sources={"sequences": "sequences_as_functions", "polynomials": "polynomial_functions",
                    "exponential": "exponential_functions", "logarithms": "logarithmic_functions"}),
    Course("apphysics1", "AP Physics 1", "AP Physics 1: Algebra-Based", "Mechanics, rotation & fluids", 20261204,
           ("physics", "Physics 1"), "phys",
           [("kinematics", "Unit 1 · Kinematics", ["motion_1d", "motion_2d"]),
            ("dynamics", "Unit 2 · Force & Translational Dynamics",
             ["newtons_laws", "friction_inclines", "circular_gravity"]),
            ("energy", "Unit 3 · Work, Energy & Power", ["work_power", "energy_conservation"]),
            ("momentum", "Unit 4 · Linear Momentum", ["impulse_momentum", "collisions"]),
            ("torque", "Unit 5 · Torque & Rotational Dynamics", ["torque_equilibrium", "rotational_dynamics"]),
            ("rotating_systems", "Unit 6 · Energy & Momentum of Rotating Systems",
             ["rotational_energy", "angular_momentum_orbits"]),
            ("oscillations", "Unit 7 · Oscillations", ["shm_period", "shm_energy"]),
            ("fluids", "Unit 8 · Fluids", ["pressure_buoyancy", "fluid_flow"])],
           # 42 questions in 85 minutes from the May 2027 exam on (40 in 80 before).
           [("Section I · Multiple choice", 42, 85, {"quotas": [{"tag": "reasoning", "count": 14}, {"tag": "multistep", "count": 6}]})],
           "This mirrors the multiple-choice section of the exam: 42 questions in 85 minutes, calculator allowed. "
           "The last 20 are 14 that ask for reasoning rather than a calculation (how one quantity depends on another, "
           "answers in symbols, and claims with their reasons) and six that take several steps. Free-response tasks are practiced separately, from the home screen.\n", bank_per_tier=16, stems=True),
    Course("apchem", "AP Chem", "AP Chemistry", "Atoms to electrochemistry", 20261205,
           ("chemistry", "Chemistry"), "chem",
           [("atomic_structure", "Unit 1 · Atomic Structure & Properties",
             ["moles_formulas", "atomic_structure_trends"]),
            ("compound_structure", "Unit 2 · Compound Structure & Properties", ["bonding_solids", "lewis_vsepr"]),
            ("substances_mixtures", "Unit 3 · Properties of Substances & Mixtures",
             ["intermolecular_forces", "gases", "solutions_spectroscopy"]),
            ("reactions", "Unit 4 · Chemical Reactions", ["stoichiometry", "reaction_types"]),
            ("kinetics", "Unit 5 · Kinetics", ["rate_laws", "mechanisms_energy"]),
            ("thermochemistry", "Unit 6 · Thermochemistry", ["calorimetry", "enthalpy"]),
            ("equilibrium", "Unit 7 · Equilibrium", ["equilibrium_constants", "equilibrium_shifts"]),
            ("acids_bases", "Unit 8 · Acids & Bases", ["ph_weak_acids", "buffers_titrations"]),
            ("thermodynamics", "Unit 9 · Thermodynamics & Electrochemistry",
             ["entropy_free_energy", "electrochemistry"])],
           [("Section I · Multiple choice", 60, 90, {"sets": [{"tag": "by-topic", "count": 4, "size": 3}],
                                                     "quotas": [{"tag": "data-question", "count": 20}, {"tag": "multistep", "count": 8}]})],
           "This mirrors the multiple-choice section of the exam: 60 questions in 90 minutes, calculator allowed. It "
           "opens with four sets of three questions, each on one experiment, table or drawing. The next 20 stand alone; "
           "then 20 use graphs, spectra, particle diagrams and tables, and the last eight take several steps. "
           "Any constants or molar masses a question needs are given in it. Free-response tasks are practiced "
           "separately, from the home screen.\n", bank_per_tier=16, stems=True, numeric=False),
    Course("apush", "APUSH", "AP U.S. History", "1491 to the present, period by period", 20261206,
           ("us_history", "U.S. History"), "ush",
           [("period_1", "Period 1 · 1491–1607", ["apush_period_1"]),
            ("period_2", "Period 2 · 1607–1754", ["apush_p2_founding", "apush_p2_society"]),
            ("period_3", "Period 3 · 1754–1800", ["apush_p3_independence", "apush_p3_republic"]),
            ("period_4", "Period 4 · 1800–1848", ["apush_p4_early_republic", "apush_p4_jacksonian"]),
            ("period_5", "Period 5 · 1844–1877", ["apush_p5_sectional_crisis", "apush_p5_civil_war"]),
            ("period_6", "Period 6 · 1865–1898", ["apush_p6_industry_labor", "apush_p6_politics_reform"]),
            ("period_7", "Period 7 · 1890–1945", ["apush_p7_progressive_era", "apush_p7_depression_war"]),
            ("period_8", "Period 8 · 1945–1980", ["apush_p8_cold_war", "apush_p8_rights_reform"]),
            ("period_9", "Period 9 · 1980–present", ["apush_period_9"])],
           [("Section I, Part A · Multiple choice", 55, 55, {"sets": [{"tag": "source-set", "count": 18, "size": 3}]})],
           "This mirrors the multiple-choice part of the exam: 55 questions in 55 minutes. Fifty-four of them come "
           "in eighteen sets of three, each on a source: a document, a passage by a historian, a picture, a map, a "
           "chart or a table. One question stands alone. On the real exam the sets have three or four questions. The "
           "short-answer and essay parts are practiced separately, from the home screen.\n",
           bank_per_tier=10, stems=True, numeric=False),
]

from .ap_exams2 import courses as _more_courses  # noqa: E402

COURSES += _more_courses(Course)

AP_PLANS = {c.id: c.plan() for c in COURSES}
