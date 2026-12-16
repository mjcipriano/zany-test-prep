"""The second group of AP courses. Same shape as ap_exams.COURSES; kept apart
so each course's catalog entry sits near its own generator module."""
from __future__ import annotations

STATS_TITLES = {
    "stat_describing": "Describing Distributions", "stat_standardizing": "z-Scores, Percentiles & Transformations",
    "stat_normal": "The Normal Distribution", "stat_probability": "Probability Rules",
    "stat_random_variables": "Random Variables", "stat_binomial": "The Binomial Distribution",
    "stat_sampling_dist": "Sampling Distributions", "stat_ci_proportion": "Confidence Intervals for a Proportion",
    "stat_test_proportion": "Significance Tests for a Proportion", "stat_two_proportions": "Comparing Two Proportions",
    "stat_t_intervals": "Confidence Intervals for a Mean", "stat_t_tests": "Significance Tests for Means",
    "stat_correlation": "Scatterplots & Correlation", "stat_regression": "Least-Squares Regression",
}


# (generator module, exam id, short name, full name, tagline, seed, (domain id, domain name), slug,
#  [(test module name, questions, minutes)], test intro, extra titles)
CONCEPT_COURSES = [
    ("psych_gen", "appsych", "AP Psych", "AP Psychology", "Mind, brain & behavior", 20261215,
     ("psychology", "Psychology"), "psy", [("Section I · Multiple choice", 75, 90)],
     "This mirrors the multiple-choice section of the exam: 75 questions in 90 minutes, four choices each. Questions "
     "ask you to define concepts and apply them to situations; the real exam also includes questions on research "
     "design and data. The free-response section is not included.\n", {}),
    ("hug_gen", "aphug", "AP Human Geo", "AP Human Geography", "People, places & patterns", 20261216,
     ("human_geography", "Human Geography"), "hug", [("Section I · Multiple choice", 60, 60)],
     "This mirrors the multiple-choice section of the exam: 60 questions in 60 minutes. Questions ask you to define "
     "concepts and apply them to places and situations; the real exam also uses maps, graphs and images. The "
     "free-response section is not included.\n", {}),
    ("gov_gen", "apgov", "AP Gov", "AP U.S. Government & Politics", "Constitution, institutions & participation", 20261217,
     ("us_government", "U.S. Government"), "gov", [("Section I · Multiple choice", 55, 80)],
     "This mirrors the multiple-choice section of the exam: 55 questions in 80 minutes. Questions ask you to define "
     "concepts, recognize them in situations and recall landmark cases and documents; the real exam also uses "
     "charts, maps and text excerpts. The free-response section is not included.\n", {}),
    ("world_gen", "apworld", "AP World", "AP World History: Modern", "1200 to the present", 20261218,
     ("world_history", "World History"), "wh", [("Section I, Part A · Multiple choice", 55, 55)],
     "This mirrors the timing of the multiple-choice part of the exam: 55 questions in 55 minutes. Questions test "
     "causes, effects, chronology and short source passages; the real exam ties every question to a source. The "
     "short-answer and essay parts are not included.\n", {}),
    ("euro_gen", "apeuro", "AP Euro", "AP European History", "1450 to the present", 20261225,
     ("european_history", "European History"), "eu", [("Section I, Part A · Multiple choice", 55, 55)],
     "This mirrors the timing of the multiple-choice part of the exam: 55 questions in 55 minutes. Questions test "
     "causes, effects, chronology and short source passages; the real exam ties every question to a source. The "
     "short-answer and essay parts are not included.\n", {}),
    ("bio_gen", "apbio", "AP Bio", "AP Biology", "Cells, genes, evolution & ecology", 20261219,
     ("biology", "Biology"), "bio", [("Section I · Multiple choice", 60, 90)],
     "This mirrors the multiple-choice section of the exam: 60 questions in 90 minutes. Questions ask you to define "
     "concepts, apply them to situations and do the course's standard calculations; the real exam leans more on "
     "data and experiments. The free-response section is not included.\n", {}),
    ("env_gen", "apes", "AP Enviro", "AP Environmental Science", "Ecosystems, resources & pollution", 20261221,
     ("environmental_science", "Environmental Science"), "env", [("Section I · Multiple choice", 80, 90)],
     "This mirrors the multiple-choice section of the exam: 80 questions in 90 minutes. Questions ask you to define "
     "concepts, recognize them in situations and do the course's standard calculations; the real exam also uses "
     "graphs, maps, data tables and short readings. The free-response section is not included.\n", {}),
    ("macro_gen", "apmacro", "AP Macro", "AP Macroeconomics", "Output, prices, money & trade", 20261222,
     ("macroeconomics", "Macroeconomics"), "mac", [("Section I · Multiple choice", 60, 70)],
     "This mirrors the multiple-choice section of the exam: 60 questions in 70 minutes. Questions ask you to define "
     "concepts, recognize them in situations and do the course's standard calculations; the real exam also asks you "
     "to read and reason from graphs such as aggregate demand and supply. The free-response section is not included.\n", {}),
    ("micro_gen", "apmicro", "AP Micro", "AP Microeconomics", "Markets, firms & market failure", 20261223,
     ("microeconomics", "Microeconomics"), "mic", [("Section I · Multiple choice", 60, 70)],
     "This mirrors the multiple-choice section of the exam: 60 questions in 70 minutes. Questions ask you to define "
     "concepts, recognize them in situations and do the course's standard calculations; the real exam also asks you "
     "to read and reason from graphs of markets and firms. The free-response section is not included.\n", {}),
    ("csp_gen", "apcsp", "AP CSP", "AP Computer Science Principles", "Programs, data & the Internet", 20261224,
     ("computer_science", "Computer Science"), "csp", [("End-of-course exam · Multiple choice", 70, 120)],
     "This mirrors the end-of-course exam: 70 questions in 120 minutes, four choices each. Questions ask you to "
     "define concepts, recognize them in situations and read programs written in the exam's pseudocode. The real "
     "exam also has eight questions with two correct answers, a set on a reading passage, and programs that move a "
     "robot on a grid. The Create performance task is not included.\n", {}),
]


def courses(Course):
    import importlib

    from . import concept_gen, stats_gen  # noqa: F401  (fills concept_gen.TITLES)
    built = []
    for (module, cid, name, display, tagline, seed, domain, slug, test, intro, extra) in CONCEPT_COURSES:
        mod = importlib.import_module(f"{__package__}.{module}")
        built.append(Course(cid, name, display, tagline, seed, domain, slug, list(mod.UNITS), test, intro,
                            bank_per_tier=12, stems=True, numeric=False,
                            titles={**concept_gen.TITLES, **getattr(mod, "TITLES", {}), **extra}))
    titles = {**STATS_TITLES, **concept_gen.TITLES}
    stats = [
        Course("apstats", "AP Stats", "AP Statistics", "Data, probability & inference", 20261214,
               ("statistics_ap", "Statistics"), "stat",
               [("stat_u1", "Unit 1 · One-Variable Data & Collecting Data",
                 ["stat_describing", "stat_standardizing", "stat_normal", "stat_sampling", "stat_experiments"]),
                ("stat_u2", "Unit 2 · Probability & Random Variables",
                 ["stat_probability", "stat_random_variables", "stat_binomial", "stat_sampling_dist"]),
                ("stat_u3", "Unit 3 · Inference for Proportions",
                 ["stat_ci_proportion", "stat_test_proportion", "stat_two_proportions"]),
                ("stat_u4", "Unit 4 · Inference for Means", ["stat_t_intervals", "stat_t_tests"]),
                ("stat_u5", "Unit 5 · Regression Analysis", ["stat_correlation", "stat_regression"])],
               [("Section I · Multiple choice", 42, 90)],
               "This mirrors the multiple-choice section of the exam as it runs from May 2027: 42 questions in 90 "
               "minutes, four choices each. Critical values and normal areas a question needs are given in it. The "
               "free-response section is not included.\n",
               bank_per_tier=12, stems=True, numeric=False, titles=titles),
    ]
    return stats + built + [_lang(Course), _lit(Course)]


def _lit(Course):
    # AP English Literature: four concept topics plus reading questions on
    # public-domain poems and prose, written by hand in fixed numbers per tier.
    from . import concept_gen, lit_gen
    return Course(
        "aplit", "AP Lit", "AP English Literature & Composition", "Poetry, fiction & drama", 20261226,
        ("english_literature", "English Literature"), "lit", list(lit_gen.UNITS),
        [("Section I · Multiple choice", 55, 60)],
        "This mirrors the timing of the multiple-choice section: 55 questions in 60 minutes. You get four sets of "
        "twelve questions, each on one poem or one passage of fiction or drama, then seven questions on literary "
        "terms. The real exam has five sets of 8 to 13 questions, at least two on poetry and two on prose, and no "
        "separate questions on terms. The three essays of the free-response section are not included.\n",
        bank_per_tier=0, stems=True, numeric=False,
        titles={**concept_gen.TITLES, **lit_gen.TITLES}, tiers=dict(lit_gen.TIERS), bank=dict(lit_gen.BANK))


def _lang(Course):
    # AP English Language: three concept topics plus reading and revision
    # questions written by hand, which come in fixed numbers per tier.
    from . import concept_gen, lang_gen
    return Course(
        "aplang", "AP Lang", "AP English Language & Composition", "Rhetoric, argument & revision", 20261220,
        ("english_language", "English Language"), "lang", list(lang_gen.UNITS),
        [("Section I · Multiple choice", 45, 60)],
        "This mirrors the timing of the multiple-choice section: 45 questions in 60 minutes. You get three sets of "
        "twelve questions, each on one nonfiction passage or one student's draft, then nine questions on the terms "
        "of rhetoric. The real exam has five shorter sets and no separate questions on terms. The three essays of "
        "the free-response section are not included.\n",
        bank_per_tier=0, stems=True, numeric=False,
        titles={**concept_gen.TITLES, **lang_gen.TITLES}, tiers=dict(lang_gen.TIERS), bank=dict(lang_gen.BANK))
