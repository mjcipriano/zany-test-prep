# AP Statistics (`apstats`)

**Specification read:** all through a summarizing fetch (stored copies of 17 Dec 2026), not the raw text.
- *AP Statistics Course and Exam Description*, effective Fall 2026: https://apcentral.collegeboard.org/media/pdf/ap-statistics-course-and-exam-description.pdf
- AP Statistics course page (unit and practice weights, 2026-27): https://apcentral.collegeboard.org/courses/ap-statistics
- AP Statistics exam page (May 11, 2027): https://apcentral.collegeboard.org/courses/ap-statistics/exam
- Revisions page (what changed for 2026-27): https://apcentral.collegeboard.org/courses/ap-statistics/future-revisions

## Verdict
The revised five-unit framework is confirmed for May 2027, and the app already follows it, not the nine-unit one: 42 questions, 90 minutes and four choices match. Inside that frame the bank is accurate but narrow: chi-square tests (Topics 3.14–3.15) and investigative questions (Practice 1) are absent, and about 60% of questions compute a number where the exam asks for that in 25–35%. Of about 570 keys I recomputed, one is wrong as printed.

## Coverage against the official outline
App share uses official placement (the app files the normal distribution under Unit 1; the CED puts it at 2.11).

| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 One-Variable Data and Collecting Data | 20–30% | `stat_describing`, `stat_standardizing`, `stat_sampling`, `stat_experiments` | 288 (25.1%) | Weight good; 1.1–1.4 missing |
| 2 Probability, Random Variables, Distributions | 15–25% | `stat_probability`, `stat_random_variables`, `stat_binomial`, `stat_normal`, `stat_sampling_dist` | 360 (31.4%) | Over-weighted; 35 questions on removed content; 2.1 graphs missing |
| 3 Inference for Proportions | 15–25% | `stat_ci_proportion`, `stat_test_proportion`, `stat_two_proportions` | 212 (18.5%) | Chi-square missing |
| 4 Inference for Means | 10–20% | `stat_t_intervals`, `stat_t_tests` | 144 (12.5%) | Thin: no two-sample or paired intervals |
| 5 Regression Analysis | 10–20% | `stat_correlation`, `stat_regression` | 144 (12.5%) | Good |

## Gaps

### G1. No chi-square tests
- Severity: High
- Kind: missing topic
- Official: Topics 3.14–3.15 (homogeneity and independence); the formula sheet carries the statistic and Table C. Only goodness of fit was removed.
- App: zero hits for "chi-square" or "χ" in questions or lessons.
- Suggested work: a chi-square skill on two-way tables: which test, expected count, df, condition, conclusion.
- Size: M

### G2. Too much calculation, too little judgement in context
- Severity: High
- Kind: skills
- Official: multiple-choice weights: Formulate Questions 5–10%, Collect Data 20–30%, Analyze Data 25–35%, Interpret Results 25–35%. About 7 of the CED's 24 sample questions calculate.
- App: 694 of 1,148 (60%) have four numeric options. Choosing a procedure: 13 (`p2_design`). Conditions: about 23, nearly all large counts or normality; the 10% condition and two-sample conditions are never asked. No question asks for a p-value or for what a confidence level means.
- Suggested work: per inference skill, families that name the procedure from a scenario, check all conditions, interpret results in context and weigh each error's consequences.
- Size: L

### G3. Investigative questions and the opening Unit 1 topics
- Severity: High
- Kind: missing topic
- Official: Skill 1.A; Topics 1.1–1.4 and 1.10 (investigative question, population and sample, variable types, tables, bar and pie charts).
- App: zero hits for "investigative question", "bar chart", "pie chart", "relative frequency", "stemplot"; "categorical" appears only under correlation.
- Suggested work: one skill for 1.1–1.4 and 1.10, with bar-chart figures.
- Size: M

### G4. Collecting data is vocabulary matching
- Severity: Medium
- Kind: skills
- Official: Topics 1.10–1.13 and Skill 2.B: justify a method, find the flaw in a described study, state what can be concluded.
- App: `stat_sampling` and `stat_experiments` (144 questions) rest on 20 terms with two one-sentence situations each; every question names or defines a term. Scope of inference: 4 questions, under `stat_t_tests`. Nothing on direction of bias, prospective or retrospective studies, completely randomized designs.
- Suggested work: short study vignettes asking for the best design, the flaw, the direction of bias and the justified conclusion.
- Size: M

### G5. Unit 4 lacks intervals for differences
- Severity: Medium
- Kind: thin topic
- Official: Topics 4.2 (mean difference), 4.6–4.8 (two-sample sampling distribution and interval, df by technology).
- App: `tt_two` asks only point estimate, standard error and t; matched pairs only a t statistic. No interval for either.
- Suggested work: add those interval and interpretation families.
- Size: S

### G6. Content the revision removed
- Severity: Medium
- Kind: out of date
- Official: the revisions page lists combining random variables as removed; Topic 2.9 covers one discrete variable only. Normal approximation to the binomial is not in 2.10–2.11.
- App: `rv_linear` (19) and `rv_combine` (16), plus the lesson's two bullets; about 15 `bi_normal` questions on binomial shape and approximation.
- Suggested work: replace with 2.8–2.9 interpretation in context; move `stat_normal` to Unit 2.
- Size: S

### G7. Stimulus is thin where the exam uses it
- Severity: Medium
- Kind: stimulus
- Official: 1.5–1.9 (histograms, stemplots, dotplots, boxplots, comparisons), 2.1 (mosaic plots), 2.12 (randomization distributions). A sample question offers four histograms as choices.
- App: 113 figures: 26 scatterplots, 20 simulation dot plots, 18 distribution graphs, 16 normal curves, 15 regression, but only 7 dot plots, 6 histograms, 5 box plots. Inference has none. Two-way tables (24) ask about "an entry in the row", not the context. Regression computer output is absent, but the CED samples do not use it either.
- Suggested work: more one-variable comparison graphs; contextual two-way tables; simulated sampling distributions.
- Size: M

### G8. No question sets, no calculator-level arithmetic
- Severity: Medium
- Kind: format
- Official: the revisions page gives two three-question sets (Unit 2, Unit 5). A graphing calculator, Desmos and the formula sheet with Tables A–C are available.
- App: all 1,148 are single questions; numbers suit mental arithmetic (hard binomial items use n = 3; critical values are supplied).
- Suggested work: two `sets` on the module; a share of items needing table or calculator values.
- Size: M

### G9. Hard tier is not hard
- Severity: Medium
- Kind: level
- Official: harder sample items combine steps in context.
- App: hard items include P(X ≥ 1) for n = 3 (`…binomial-hard-q08`), a standard deviation by formula (`…binomial-hard-b0003`), "what does least squares minimize" (`…regression-hard-q11`). The 48 lessons are 16 cards repeated across tiers.
- Suggested work: multi-step contextual hard items; tier-specific lesson cards.
- Size: M

### G10. Accuracy and give-away fixes
- Severity: Medium
- Kind: accuracy
- Official: not applicable.
- App: see next section.
- Suggested work: redraw when an interval end rounds to 0; cap probability options at 1; vary the interval outcome.
- Size: S

### G11. No free response
- Severity: Medium (known)
- Kind: format
- Official: Section II is 50% of the score: four 10-point questions.
- App: none.
- Suggested work: stepwise multiple-choice sets following one investigation, with a model written answer.
- Size: L

## Outside the specification, wrong or unsuitable
- `apstats-stat-stat-two-proportions-hard-q10`: interval printed as "0 to 0.2", key says "entirely above zero"; a reader of the printed interval picks "Zero is in the interval". Wrong as shown.
- `apstats-stat-stat-ci-proportion-hard-q05`: key "twice as wide"; "becomes wider" is also true.
- `apstats-stat-stat-two-proportions-easy-b0009`: 68/150 rounded to 0.45 before subtracting; true difference 0.053.
- Nine of ten difference-interval interpretations are keyed "entirely above zero".
- At least 28 probability questions offer an option above 1 (for example `apstats-stat-stat-binomial-easy-b0012`: 1.5); 22 "cannot be…" options are never correct.
- The taxi context mixes miles and kilometers; "fuel used per 100 km" is not American usage.
- Outside the framework: the 35 questions in G6.
- Nothing unsuitable for teenagers found.

## Sample read
Beyond the pack: about 240 questions (one per family per tier across all 60 families, every distinct stem in 14 interpretation families, all 46 scatterplot and simulation items) and all 48 lessons. Recomputed about 570 calculation keys: all agree except the two-proportions items above. Scatterplot, least-squares and simulation answers all check. Interval and p-value interpretations are worded correctly. Explanations are right but often one line. Wrong answers are plausible slips in calculation families, weaker in concept items.

## Not checked
- The CED's own wording (summaries only); the set count and four choices come from the revisions page.
- How figures and tables render on a phone.
- About 35 of the 113 figure questions (mostly normal curves, distribution graphs, box plots) were not individually checked.
- Generators: only the course definition and term tables read; nothing run.
