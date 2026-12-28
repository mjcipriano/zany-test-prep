"""The second group of AP courses. Same shape as ap_exams.COURSES; kept apart
so each course's catalog entry sits near its own generator module."""
from __future__ import annotations

STATS_TITLES = {
    "stat_describing": "Describing Distributions", "stat_standardizing": "z-Scores, Percentiles & Transformations",
    "stat_normal": "The Normal Distribution", "stat_probability": "Probability Rules",
    "stat_random_variables": "Random Variables", "stat_binomial": "The Binomial Distribution",
    "stat_sampling_dist": "Sampling Distributions", "stat_ci_proportion": "Confidence Intervals for a Proportion",
    "stat_test_proportion": "Significance Tests for a Proportion", "stat_two_proportions": "Comparing Two Proportions",
    "stat_chi_square": "Chi-Square Tests for Two-Way Tables",
    "stat_t_intervals": "Confidence Intervals for a Mean", "stat_t_tests": "Significance Tests for Means",
    "stat_correlation": "Scatterplots & Correlation", "stat_regression": "Least-Squares Regression",
}


# (generator module, exam id, short name, full name, tagline, seed, (domain id, domain name), slug,
#  [(test module name, questions, minutes)], test intro, extra titles)
CONCEPT_COURSES = [
    ("psych_gen", "appsych", "AP Psych", "AP Psychology", "Mind, brain & behavior", 20261215,
     ("psychology", "Psychology"), "psy", [("Section I · Multiple choice", 75, 90, {"sets": [{"tag": "by-topic", "count": 5, "size": 3}], "quotas": [{"tag": "data-question", "count": 15}]})],
     "This mirrors the multiple-choice section of the exam: 75 questions in 90 minutes, four choices each. The first "
     "15 come in five sets on a short study or report, as the real exam has some; the next 45 ask you to define concepts "
     "and apply them to situations; the last 15 give you a study, a table or a graph. "
     "Free-response tasks are practiced separately, from the home screen.\n", {}),
    ("hug_gen", "aphug", "AP Human Geo", "AP Human Geography", "People, places & patterns", 20261216,
     ("human_geography", "Human Geography"), "hug", [("Section I · Multiple choice", 60, 60, {"sets": [{"tag": "by-topic", "count": 4, "size": 3}], "quotas": [{"tag": "data-question", "count": 12}]})],
     "This mirrors the multiple-choice section of the exam: 60 questions in 60 minutes, five choices each. The first 12 come "
     "in four sets of three, each on a table, a graph or a short text. The next 36 ask you to define concepts, apply them to "
     "places and situations and read maps, and the last 12 use tables and figures. The real exam also uses photographs and "
     "satellite images. Free-response tasks are practiced separately, from the home screen.\n", {}),
    ("gov_gen", "apgov", "AP Gov", "AP U.S. Government & Politics", "Constitution, institutions & participation", 20261217,
     ("us_government", "U.S. Government"), "gov", [("Section I · Multiple choice", 55, 80, {"sets": [{"tag": "document-set", "count": 3, "size": 3}], "quotas": [{"tag": "data-question", "count": 18}]})],
     "This mirrors the multiple-choice section of the exam: 55 questions in 80 minutes. The first nine come in three "
     "sets, each on a text: an excerpt from a foundational document, or a Supreme Court case to compare with a required one. "
     "The next 28 ask you to define concepts and apply them to situations; the last 18 use tables and charts. The real "
     "exam also uses political cartoons, maps and infographics. Free-response tasks are practiced separately, from the "
     "home screen.\n", {}),
    ("world_gen", "apworld", "AP World", "AP World History: Modern", "1200 to the present", 20261218,
     ("world_history", "World History"), "wh", [("Section I, Part A · Multiple choice", 55, 55, {"sets": [{"tag": "source-set", "count": 18, "size": 3}]})],
     "This mirrors the multiple-choice part of the exam: 55 questions in 55 minutes. Fifty-four of them come "
     "in eighteen sets of three, each on a source: a document, a passage by a historian, a picture, a map, a "
     "chart or a table. One question stands alone. On the real exam the sets have three or four questions. The "
     "short-answer and essay parts are practiced separately, from the home screen.\n", {}),
    ("euro_gen", "apeuro", "AP Euro", "AP European History", "1450 to the present", 20261225,
     ("european_history", "European History"), "eu", [("Section I, Part A · Multiple choice", 55, 55, {"sets": [{"tag": "source-set", "count": 18, "size": 3}]})],
     "This mirrors the multiple-choice part of the exam: 55 questions in 55 minutes. Fifty-four of them come "
     "in eighteen sets of three, each on a source: a document, a passage by a historian, a picture, a map, a "
     "chart or a table. One question stands alone. On the real exam the sets have three or four questions. The "
     "short-answer and essay parts are practiced separately, from the home screen.\n", {}),
    ("bio_gen", "apbio", "AP Bio", "AP Biology", "Cells, genes, evolution & ecology", 20261219,
     ("biology", "Biology"), "bio", [("Section I · Multiple choice", 60, 90, {"sets": [{"tag": "by-topic", "count": 4, "size": 3}],
                                                                       "quotas": [{"tag": "data-question", "count": 20}, {"tag": "multistep", "count": 6}]})],
     "This mirrors the multiple-choice section of the exam: 60 questions in 90 minutes. It opens with four sets of three "
     "questions, each on one study or table; on the real exam a set has four or five. The next 22 ask you to define "
     "concepts, apply them to situations and do the course's standard calculations; then 20 use tables, graphs, "
     "pedigrees and cladograms, and the last six take several steps. Free-response tasks are practiced separately, from the home screen.\n", {}),
    ("env_gen", "apes", "AP Enviro", "AP Environmental Science", "Ecosystems, resources & pollution", 20261221,
     ("environmental_science", "Environmental Science"), "env", [("Section I · Multiple choice", 80, 90, {"sets": [{"tag": "data-set", "count": 6, "size": 3}, {"tag": "text-set", "count": 2, "size": 3}],
                                                               "quotas": [{"tag": "multistep", "count": 8}]})],
     "This mirrors the multiple-choice section of the exam: 80 questions in 90 minutes. The first 24 come in eight sets of three: "
     "six sets on a table or a graph and two on a short text. The rest stand alone. They ask you to explain ideas, recognize them in "
     "situations, do the course's standard calculations and read tables, graphs and diagrams; the last eight take several steps. The real "
     "exam also uses maps, and its sets differ in length. Free-response tasks are practiced separately, from the home screen.\n", {}),
    ("macro_gen", "apmacro", "AP Macro", "AP Macroeconomics", "Output, prices, money & trade", 20261222,
     ("macroeconomics", "Macroeconomics"), "mac", [("Section I · Multiple choice", 60, 70, {"sets": [{"tag": "by-topic", "count": 2, "size": 2}],
                                                                             "quotas": [{"tag": "reasoning", "count": 18}]})],
     "This mirrors the multiple-choice section of the exam: 60 questions in 70 minutes. Questions ask you to define "
     "concepts, recognize them in situations, do the course's standard calculations and read its graphs: "
     "production possibilities, supply and demand, the business cycle, aggregate demand and supply, the money market, the market "
     "for reserves, loanable funds, the Phillips curve, the aggregate production function and foreign exchange. The last 18 follow "
     "a change through one market or several, or work from a table. Each question has five choices, as in the College Board's samples. "
     "Free-response tasks are practiced separately, from the home screen.\n", {}),
    ("micro_gen", "apmicro", "AP Micro", "AP Microeconomics", "Markets, firms & market failure", 20261223,
     ("microeconomics", "Microeconomics"), "mic", [("Section I · Multiple choice", 60, 70,
       {"sets": [{"tag": "by-topic", "count": 2, "size": 2}], "quotas": [{"tag": "reasoning", "count": 18}]})],
     "This mirrors the multiple-choice section of the exam: 60 questions in 70 minutes, with five choices each. "
     "Questions ask you to define concepts, recognize them in situations, do the course's standard calculations and "
     "read its graphs: supply and demand, price controls, taxes, subsidies and tariffs, a firm's cost curves, "
     "monopoly, monopolistic competition, labor markets, externalities and Lorenz curves. Games between two firms "
     "are shown as payoff tables. The last 18 follow a change to its results, or work from a table or a graph. "
     "Free-response tasks are practiced separately, from the home screen.\n", {}),
    ("csp_gen", "apcsp", "AP CSP", "AP Computer Science Principles", "Programs, data & the Internet", 20261224,
     ("computer_science", "Computer Science"), "csp",
     [("End-of-course exam · Multiple choice", 70, 120,
       {"sets": [{"tag": "reading", "count": 1, "size": 5}], "quotas": [{"tag": "reasoning", "count": 12}, {"tag": "select-two", "count": 8}]})],
     "This mirrors the end-of-course exam: 70 questions in 120 minutes, four choices each. As on the exam, one set "
     "of five questions follows a passage about a computing innovation, 57 single questions cover the five big "
     "ideas (programs in the exam's pseudocode and robot programs among them; the last 12 ask you to complete, "
     "test and compare programs or to reason about a design), and the final eight ask for two "
     "correct answers. On the exam you select two options; here the four statements are numbered and you choose "
     "the pair. The Create performance task is not included; written-response tasks "
     "like the exam's are practiced separately, from the home screen.\n", {}),
]


def courses(Course):
    import importlib

    from . import concept_gen, stats_gen  # noqa: F401  (fills concept_gen.TITLES)
    built = []
    for (module, cid, name, display, tagline, seed, domain, slug, test, intro, extra) in CONCEPT_COURSES:
        mod = importlib.import_module(f"{__package__}.{module}")
        authored = getattr(mod, "TIERS", {})          # topics written by hand come in fixed numbers
        built.append(Course(cid, name, display, tagline, seed, domain, slug, list(mod.UNITS), test, intro,
                            bank_per_tier=0 if authored else 12, stems=True, numeric=False,
                            titles={**concept_gen.TITLES, **getattr(mod, "TITLES", {}), **extra},
                            tiers=dict(authored), bank=dict(getattr(mod, "BANK", {})) if authored else {}))
    titles = {**STATS_TITLES, **concept_gen.TITLES}
    stats = [
        Course("apstats", "AP Stats", "AP Statistics", "Data, probability & inference", 20261214,
               ("statistics_ap", "Statistics"), "stat",
               [("stat_u1", "Unit 1 · One-Variable Data & Collecting Data",
                 ["stat_describing", "stat_standardizing", "stat_normal", "stat_sampling", "stat_experiments"]),
                ("stat_u2", "Unit 2 · Probability & Random Variables",
                 ["stat_probability", "stat_random_variables", "stat_binomial", "stat_sampling_dist"]),
                ("stat_u3", "Unit 3 · Inference for Proportions",
                 ["stat_ci_proportion", "stat_test_proportion", "stat_two_proportions", "stat_chi_square"]),
                ("stat_u4", "Unit 4 · Inference for Means", ["stat_t_intervals", "stat_t_tests"]),
                ("stat_u5", "Unit 5 · Regression Analysis", ["stat_correlation", "stat_regression"])],
               [("Section I · Multiple choice", 42, 90, {
                   # The exam has two sets of three questions, one from Unit 2 and one from Unit 5.
                   "sets": [{"tag": "unit-2-set", "count": 1, "size": 3}, {"tag": "unit-5-set", "count": 1, "size": 3}],
                   "quotas": [{"tag": "multistep", "count": 7}]})],
               "This mirrors the multiple-choice section of the exam as it runs from May 2027: 42 questions in 90 "
               "minutes, four choices each. Two sets of three questions share a source, one from Unit 2 and one from "
               "Unit 5. Critical values and normal areas a question needs are given in it. The "
               "last seven take several steps. Free-response tasks are practiced "
               "separately, from the home screen.\n",
               bank_per_tier=12, stems=True, numeric=False, titles=titles),
    ]
    return stats + built + [_lang(Course), _lit(Course)]


def _lit(Course):
    # AP English Literature: four concept topics plus reading questions on poems
    # and prose (public domain, and five texts of our own), written by hand.
    from . import concept_gen, lit_gen
    return Course(
        "aplit", "AP Lit", "AP English Literature & Composition", "Poetry, fiction & drama", 20261228,
        ("english_literature", "English Literature"), "lit", list(lit_gen.UNITS),
        [("Section I · Multiple choice", 55, 60, {"sets": [
            {"tag": "poetry", "count": 1, "size": 11}, {"tag": "prose", "count": 1, "size": 11},
            {"tag": "poetry", "count": 1, "size": 11}, {"tag": "prose", "count": 1, "size": 11},
            {"count": 1, "size": 11}]})],
        "This mirrors the multiple-choice section: 55 questions in 60 minutes, in five sets of eleven, each on one "
        "poem or one passage of fiction or drama. At least two sets are poetry and two are prose, as on the exam, "
        "whose sets run from 8 to 13 questions. The reading questions cover 61 texts, 29 poems and 32 passages of "
        "fiction or drama, from Shakespeare and Bradstreet to Hurston, Toomer, Woolf and Faulkner. Of these, 56 were "
        "first published in 1930 or earlier, because later writing is still in copyright in the United States. The "
        "exam draws more on recent work, so three poems and two stories were written for this app; their title lines "
        "say so. The three essays are "
        "practiced separately, from the home screen.\n",
        bank_per_tier=0, stems=True, numeric=False,
        titles={**concept_gen.TITLES, **lit_gen.TITLES}, tiers=dict(lit_gen.TIERS), bank=dict(lit_gen.BANK))


def _lang(Course):
    # AP English Language: reading and revision questions written by hand, which come
    # in fixed numbers per tier, and three concept topics as a warm-up. The practice
    # test deals only the exam-length sets (lang_sets.py): one text printed before 1900
    # and one since, then three drafts.
    from . import concept_gen, lang_gen
    return Course(
        "aplang", "AP Lang", "AP English Language & Composition", "Rhetoric, argument & revision", 20261220,
        ("english_language", "English Language"), "lang", list(lang_gen.UNITS),
        [("Section I · Multiple choice", 45, 60, {"sets": [
            {"tag": "reading-earlier", "count": 1, "size": 12}, {"tag": "reading-later", "count": 1, "size": 12},
            {"tag": "writing-draft", "count": 2, "size": 8}, {"tag": "writing-draft", "count": 1, "size": 5}]})],
        "This mirrors the multiple-choice section: 45 questions in 60 minutes. Two nonfiction passages of 600 to 850 "
        "words come first, one printed before 1900 and one since, with twelve reading questions each. Then come three "
        "student drafts of about 300 words, with eight, eight and five writing questions. The exam has the same "
        "split: 23 to 25 reading questions and 20 to 22 writing questions. With fourteen "
        "passages and twelve drafts, you can take four tests before a draft comes back. The three essays are practiced "
        "separately, from the home screen.\n",
        bank_per_tier=0, stems=True, numeric=False,
        titles={**concept_gen.TITLES, **lang_gen.TITLES}, tiers=dict(lang_gen.TIERS), bank=dict(lang_gen.BANK))
