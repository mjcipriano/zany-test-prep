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


def courses(Course):
    from . import concept_gen, stats_gen  # noqa: F401  (fills concept_gen.TITLES)
    titles = {**STATS_TITLES, **concept_gen.TITLES}
    return [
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
