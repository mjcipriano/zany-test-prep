"""Teaching cards for the second group of AP courses (Statistics, World History,
U.S. Government, Psychology, Human Geography, Biology).

Concept-table topics build their own cards (see concept_gen.topic); the cards
written out here are for the topics whose questions are generated.
"""
from __future__ import annotations

from . import concept_gen
from . import bio_gen, csp_gen, env_gen, euro_gen, gov_gen, hug_gen, lang_gen, lit_gen, macro_gen, micro_gen, psych_gen, stats_gen, world_gen  # noqa: F401  (importing a generator registers its concept-table cards)
from .teaching_ap import card

TEACHING_AP2 = {
    # ---- Statistics ---------------------------------------------------------------------
    "stat_describing": card(
        "Describing Distributions",
        "Describe a distribution of quantitative data by its shape, center and variability, and note anything unusual. "
        "Which summary numbers to use depends on the shape.",
        ["Shape: symmetric, skewed right (long tail to the right), skewed left, uniform, bimodal.",
         "Skew pulls the mean toward the tail; the median resists it.",
         "IQR = Q3 − Q1. A value is an outlier if it is more than 1.5 × IQR beyond a quartile. Another common rule: more than 2 standard deviations from the mean.",
         "Skewed data or outliers: use the median and IQR. Symmetric data: the mean and standard deviation."],
        "Five-number summary 12, 20, 26, 32, 50: IQR = 12, so the upper fence is 32 + 18 = 50 and the lower fence is 20 − 18 = 2. "
        "No value is an outlier.",
        ("Reading histograms, dot plots and box plots",
         "A graph gives the same summaries as a list of data, if you count with care.",
         ["Histogram: the height of a bar is how many values fall in its interval. To find the interval that holds the median, "
          "add the heights from the left until you reach the middle value.",
          "Dot plot: each dot is one value. Count dots in order to find the median and the quartiles.",
          "Box plot: the box runs from Q1 to Q3 with a line at the median, and the whiskers reach the smallest and largest "
          "values that are not outliers. Outliers are marked one by one. Each of its four parts holds about 25% of the values, however long it is."])),
    "stat_standardizing": card(
        "z-Scores, Percentiles & Transformations",
        "A z-score says how many standard deviations a value lies from the mean, which lets you compare values from "
        "different distributions.",
        ["z = (value − mean) ÷ standard deviation.",
         "A percentile is the percent of the distribution at or below a value.",
         "Adding a constant shifts the mean but leaves the standard deviation alone.",
         "Multiplying by a constant multiplies both the mean and the standard deviation."],
        "A score of 82 on a test with mean 70 and SD 8 has z = 1.5. A score of 30 on a test with mean 24 and SD 3 has z = 2, "
        "so the second is the better result."),
    "stat_normal": card(
        "The Normal Distribution",
        "A normal distribution is symmetric and bell-shaped, fixed by its mean and standard deviation. Standardize a value "
        "to find the proportion of the distribution below it.",
        ["68–95–99.7 rule: about 68% of values lie within 1 SD of the mean, 95% within 2, 99.7% within 3.",
         "Area to the right = 1 − area to the left; the curve is symmetric about the mean.",
         "Area between two values = the larger left-area minus the smaller.",
         "Working backward: value = mean + z × SD."],
        "Heights are normal with mean 170 cm and SD 10 cm. About 95% lie between 150 and 190, so about 2.5% are taller "
        "than 190 cm.",
        ("Reading a normal curve",
         "On the graph of a normal curve the peak is above the mean. When the tick marks are one standard deviation apart, "
         "the 68–95–99.7 rule can be read straight off the axis.",
         ["Between the mean and one SD on either side: about 34%. Between one and two SDs: about 13.5%. Beyond two SDs: about 2.5%.",
          "Add the pieces that make up the part asked about: from 1 SD below the mean to 2 SDs above is 34 + 34 + 13.5 = 81.5%.",
          "About 16% of the values lie below the mean minus 1 SD and about 84% below the mean plus 1 SD: the 16th and 84th percentiles."])),
    "stat_probability": card(
        "Probability Rules",
        "Probability measures how often an outcome occurs in the long run. A few rules combine the probabilities of events.",
        ["Complement: P(not A) = 1 − P(A).",
         "Addition: P(A or B) = P(A) + P(B) − P(A and B).",
         "Conditional: P(A | B) = P(A and B) ÷ P(B); in a table, divide by the row or column total.",
         "Independent events: P(A | B) = P(A), and then P(A and B) = P(A) × P(B)."],
        "Of 200 students, 80 are seniors and 50 of those drive. P(drives | senior) = 50/80 = 0.625. If 100 of the 200 "
        "students drive, P(drives) = 0.5, so driving and being a senior are not independent."),
    "stat_random_variables": card(
        "Random Variables",
        "A random variable takes numerical values by chance. Its mean is the long-run average, and its standard deviation "
        "measures how much it varies.",
        ["Mean (expected value): multiply each value by its probability and add.",
         "The probabilities of all the values add to 1, so a missing one is 1 minus the rest.",
         "“At least 2” includes 2; “more than 2” does not. Add the probability of every value that qualifies.",
         "The mean is a long-run average, so it need not be a value the variable can take.",
         "The standard deviation is the typical distance of a value from the mean, in the variable's own units."],
        "X is 0, 10 or 50 dollars with probabilities 0.7, 0.2, 0.1: E(X) = 0 + 2 + 5 = 7 dollars. If the game costs 5 dollars, "
        "the expected net gain is 2 dollars.",
        ("Reading the graph of a probability distribution",
         "In the graph of a discrete random variable, the height of each bar is the probability of that value.",
         ["The heights add to 1, so a bar that is missing is 1 minus the others.",
          "P(X ≥ 2) adds the bars for 2 and above; P(X > 2) leaves out the bar for 2.",
          "Expected value: multiply each value by the height of its bar and add."])),
    "stat_binomial": card(
        "The Binomial Distribution",
        "A binomial random variable counts the successes in a fixed number of independent trials that each succeed with "
        "the same probability.",
        ["Check: two outcomes, independent trials, fixed number n, same probability p.",
         "P(X = k) = C(n, k)·pᵏ·(1 − p)ⁿ⁻ᵏ.",
         "Mean = np; standard deviation = √(np(1 − p)).",
         "In context: over many sets of n trials the count averages np, and it typically misses np by about one standard deviation."],
        "Four free throws at p = 0.5: P(exactly 2) = C(4, 2)(0.5)²(0.5)² = 6 × 0.0625 = 0.375."),
    "stat_sampling_dist": card(
        "Sampling Distributions",
        "A statistic varies from sample to sample. Its sampling distribution describes that variation, and it is what "
        "makes inference possible.",
        ["A parameter describes a population; a statistic describes a sample.",
         "Sample proportion: mean p, standard deviation √(p(1 − p)/n).",
         "Sample mean: mean μ, standard deviation σ/√n.",
         "Central limit theorem: for large n, the sample mean is approximately normal whatever the population's shape."],
        "Population SD 12, samples of 36: the sample mean has SD 12/√36 = 2. To halve it to 1, take samples of 144.",
        ("Simulated results",
         "When no formula is at hand, simulate: repeat the chance process many times and mark the result of each run on a dot plot.",
         ["Each dot is one simulated sample, not one person or one toss.",
          "Estimated probability = (number of dots that extreme) ÷ (number of dots). “15 or more” counts the dots at 15 and beyond.",
          "If results as extreme as the one observed are rare in the simulation (5% of the dots or fewer, say), chance alone "
          "is not a convincing explanation."])),
    "stat_ci_proportion": card(
        "Confidence Intervals for a Proportion",
        "A confidence interval gives a range of plausible values for a population proportion: estimate ± margin of error.",
        ["p̂ ± z*·√(p̂(1 − p̂)/n).",
         "Conditions: random sample; n at most 10% of the population; at least 10 successes and 10 failures.",
         "Interpret: 'We are 95% confident that the true proportion is between … and …'.",
         "More confidence widens the interval; a larger sample narrows it."],
        "240 of 400 say yes: p̂ = 0.60, SE = √(0.6 × 0.4/400) = 0.0245. 95% interval: 0.60 ± 1.96(0.0245) = 0.552 to 0.648."),
    "stat_test_proportion": card(
        "Significance Tests for a Proportion",
        "A significance test asks whether sample data give convincing evidence against a claim about a population.",
        ["H₀ states a value for p; Hₐ states what you suspect (<, > or ≠).",
         "z = (p̂ − p₀) ÷ √(p₀(1 − p₀)/n).",
         "P-value: the probability of a result at least this extreme if H₀ is true. Reject H₀ when P < α.",
         "Type I error: rejecting a true H₀ (probability α). Type II: failing to reject a false H₀."],
        "H₀: p = 0.5, Hₐ: p > 0.5. In 100 trials p̂ = 0.60: z = 0.10/0.05 = 2.0, P ≈ 0.023 < 0.05, so there is convincing "
        "evidence that p is greater than 0.5."),
    "stat_two_proportions": card(
        "Comparing Two Proportions",
        "To compare two groups, work with the difference between their sample proportions.",
        ["Interval: (p̂₁ − p̂₂) ± z*·√(p̂₁(1 − p̂₁)/n₁ + p̂₂(1 − p̂₂)/n₂).",
         "Test of H₀: p₁ = p₂: use the pooled proportion (all successes ÷ all trials) in the standard error.",
         "If an interval for the difference contains 0, a difference is not clearly shown.",
         "First decide the structure: one sample, two independent samples, or paired data."],
        "60 of 100 improve with a treatment and 40 of 100 with a placebo. Pooled p̂ = 100/200 = 0.5; "
        "SE = √(0.5 × 0.5 × (1/100 + 1/100)) = 0.0707; z = 0.20/0.0707 = 2.83."),
    "stat_chi_square": card(
        "Chi-Square Tests for Two-Way Tables",
        "A chi-square test compares the counts in a two-way table with the counts expected if there were no association.",
        ["Expected count = row total × column total ÷ table total.",
         "χ² adds (observed − expected)² ÷ expected over every cell; df = (rows − 1)(columns − 1).",
         "One sample classified on two variables: a test for independence. Separate samples from each group: a test for homogeneity.",
         "Conditions: random data; n at most 10% of the population; every expected (not observed) count at least 5.",
         "A small P-value is evidence of an association; it does not show cause, and a large one does not prove independence."],
        "200 students: 80 in grade 9, and 50 who choose pizza. Expected grade 9 and pizza = 80 × 50 ÷ 200 = 20. "
        "If 26 were observed, that cell adds (26 − 20)² ÷ 20 = 1.8 to χ²."),
    "stat_t_intervals": card(
        "Confidence Intervals for a Mean",
        "When the population standard deviation is unknown, estimate a mean with a t interval.",
        ["x̄ ± t*·s/√n, with n − 1 degrees of freedom.",
         "Conditions: random sample; n at most 10% of the population; n of at least 30, or no strong skew or outliers.",
         "t distributions have heavier tails than the normal and approach it as df grows.",
         "A 95% interval holds exactly the values a two-sided test at α = 0.05 would not reject."],
        "n = 25, x̄ = 50, s = 6: SE = 6/5 = 1.2. With t* = 2.064 (24 df), the 95% interval is 50 ± 2.48, or 47.52 to 52.48."),
    "stat_t_tests": card(
        "Significance Tests for Means",
        "Tests about means use the t statistic: how many standard errors the sample result lies from the hypothesized value.",
        ["One sample: t = (x̄ − μ₀) ÷ (s/√n).",
         "Paired data: take the differences and run a one-sample test on them.",
         "Two independent samples: t = (x̄₁ − x̄₂) ÷ √(s₁²/n₁ + s₂²/n₂).",
         "Random assignment supports cause and effect; random sampling supports generalizing."],
        "H₀: μ = 100. A sample of 36 has x̄ = 103 and s = 9: t = 3/(9/6) = 2.0 with 35 degrees of freedom."),
    "stat_correlation": card(
        "Scatterplots & Correlation",
        "A scatterplot shows how two quantitative variables are related. Describe direction, form and strength, and look "
        "for unusual points.",
        ["The correlation r is between −1 and 1; its sign gives the direction and its size the strength of a linear pattern.",
         "r has no units and does not change when units change or when the variables are swapped.",
         "r measures only linear association, and correlation is not causation.",
         "r² is the share of the variation in the response that the line accounts for."],
        "r = −0.8 between a car's age and its price: a strong, negative linear relationship; r² = 0.64, so about 64% of the "
        "variation in price is accounted for by age.",
        ("Reading a scatterplot",
         "Look for direction, form and strength, then for anything that departs from the pattern.",
         ["Points close to a straight line: r is near 1 or −1. A loose cloud with a drift: r is nearer 0.5 or −0.5.",
          "A pattern that bends is nonlinear, however strong it is.",
          "A point is unusual when it lies far from the pattern of the others, not because it sits at one end of it."])),
    "stat_regression": card(
        "Least-Squares Regression",
        "The least-squares line, ŷ = a + bx, predicts the response from the explanatory variable by making the sum of "
        "squared residuals as small as possible.",
        ["Slope b: the predicted change in y for each one-unit increase in x. Technology gives a, b and r.",
         "The line passes through (x̄, ȳ), so a = ȳ − b·x̄.",
         "Residual = actual − predicted. A residual plot with no pattern supports a linear model.",
         "Do not extrapolate far beyond the data."],
        "ŷ = 40 + 5x for score against hours studied. For 6 hours, ŷ = 70; a student who scored 76 has a residual of +6.",
        ("Lines and residual plots",
         "On a scatterplot with its line, the prediction for a value of x is the height of the line there, and a point's "
         "residual is how far it lies above (+) or below (−) the line.",
         ["Slope from the graph: take two points on the line and divide the change in height by the change in x.",
          "A residual plot shows each residual against x. Scattered above and below zero with no pattern: a line fits.",
          "A curve in the residual plot means a line is the wrong model. From any residual, observed = predicted + residual."])),
}

# every concept-table topic brings its own card, and so does each World or European History topic and each
# AP Lang reading or writing topic
for _skill, _card in (list(concept_gen.CARDS.items()) + list(world_gen.CARDS.items())
                      + list(euro_gen.CARDS.items())
                      + list(lang_gen.CARDS.items()) + list(lit_gen.CARDS.items())
                      + list(csp_gen.CARDS.items()) + list(macro_gen.CARDS.items())
                      + list(micro_gen.CARDS.items()) + list(env_gen.CARDS.items())):
    assert _skill not in TEACHING_AP2, _skill
    TEACHING_AP2[_skill] = _card
