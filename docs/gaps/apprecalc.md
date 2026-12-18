# AP Precalculus (`apprecalc`)

**Specification read:**
- AP Precalculus Course and Exam Description, https://apcentral.collegeboard.org/media/pdf/ap-precalculus-course-and-exam-description.pdf, cover "Effective Fall 2026".
- AP Precalculus Exam page, https://apcentral.collegeboard.org/courses/ap-precalculus/exam, 2026-27 updates effective with the May 2027 exam.
- Course page and Course at a Glance, https://apcentral.collegeboard.org/courses/ap-precalculus/course, same edition.
- AP Students assessment page, https://apstudents.collegeboard.org/courses/ap-precalculus/assessment, exam on 11 May 2027.
- Would not open fully: the PDF text for Topics 2.1–2.10 and the calculator-capability page came through cut off. For those I relied on topic titles and the exam section.

## Verdict
The three assessed units are covered in the right proportions, the timed test matches the new May 2027 layout (29 in 65 minutes, 13 in 40 minutes, four choices), and no questions are spent on unassessed Unit 4. The mathematics I checked is right except one family: 7 questions key "Linear" for tables that are not linear. The content is mostly one-step procedure. It has no calculator-active work, little reasoning or modeling, and about a dozen official topics are missing or held by one template. About 14% of the bank is below course level or outside the course.

## Coverage against the official outline
| Official unit | Official weight (MC) | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Polynomial and Rational Functions | 30–40% | rates_of_change, polynomials, function_models, rational_asymptotes, rational_zeros | 540 (33.5%) | Weight good. 1.11, 1.13 and 1.14 missing; 1.4 and 1.5 thin; `polynomials` is prerequisite algebra |
| 2 Exponential and Logarithmic Functions | 25–40% | sequences, exponential, logarithms, function_composition_inverses, exp_log_models | 540 (33.5%) | Weight good. Semi-log and residuals good; 2.13 inequalities and regression missing; series out of scope |
| 3 Trigonometric and Polar Functions | 30–35% | unit_circle_trig, sinusoidal_functions, inverse_trig_equations, trig_identities, polar_functions | 534 (33.1%) | Weight good. 3.1 missing; 3.5, 3.6, 3.10, 3.11, 3.13 and 3.15 thin; tangent over-weighted |
| 4 Parameters, Vectors and Matrices | Not assessed | none | 0 | Correct to omit. The app does not tell students so |

## Gaps

### G1. "Linear" tables that are not linear
- Severity: High
- Kind: accuracy
- Official: Topics 1.3 and 2.2. A linear function has constant change over equal input steps.
- App: `rc_function_type` draws a new slope and intercept for every x (`precalc_gen.py` line 49). All 7 questions it keys "Linear" are wrong: rates-of-change easy-b0005, b0006, b0022, b0024 and medium-b0021, q02, q09. Example: 6, 5, −7, 1, −12.
- Suggested work: draw slope and intercept once, add a test that recomputes the differences, regenerate.
- Size: S

### G2. No calculator-active practice
- Severity: High
- Kind: format
- Official: Part B (13 questions, 18.75% of the score) and free-response Part A (18.75%) require a graphing calculator, in radian mode. Expected uses: graphs and tables, zeros and intersections, numerical solutions, regressions and residual plots.
- App: no question needs technology ("regression" and "calculator" occur 0 times; 4 questions use ≈). The "Part B · calculator" module draws from the same pool as Part A.
- Suggested work: a tagged calculator pool for Part B, to be done with the student's own calculator: regression from a table then predict, solve f(x) = g(x) numerically, zeros and extrema of non-factorable models, decimal answers.
- Size: L

### G3. Free response not offered
- Severity: High
- Kind: format
- Official: four 6-point questions, 37.5% of the score: Function Concepts, Modeling a Non-Periodic Context, Modeling a Periodic Context, Symbolic Manipulations. The roadmap's "about half" is too high for this course.
- App: none.
- Suggested work: linked sets of 3 to 4 multiple-choice parts on one stimulus, one per task type, with self-check rubrics.
- Size: L

### G4. Reasoning and modeling under-practised
- Severity: High
- Kind: skills
- Official: Communication and Reasoning 30–40%, Multiple Representations 20–30%, Procedural and Symbolic Fluency 35–50%. Official samples use "because" choices and contexts with units.
- App: at most 144 questions (9%) ask to describe, interpret or justify, 28 have a reason in the choices, and Unit 3 has 14, all polar. My count, by prompt wording.
- Suggested work: justification and interpretation families in every skill: model choice with a reason, rate of change with units, limits of a model's domain.
- Size: L

### G5. Unit 3 topics missing or thin
- Severity: High
- Kind: missing topic
- Official: 3.1 Periodic Phenomena; 3.5 frequency; 3.6 phase shift; 3.10 inequalities; 3.11 secant, cosecant and cotangent functions; 3.12 identities used to solve equations; 3.13 complex numbers in polar form; 3.15 average rate of change of r.
- App: "periodic", "frequency" and "phase" occur 0 times. One question has a shift (sinusoidal-functions-hard-b0004). There are no trigonometric inequalities and no complex numbers in polar form. sec and csc appear only in 4 simplifications and 9 polar equations. 3.15 has distance toward or away from the pole (about 17) but no rates.
- Suggested work: new families for each; sinusoidal models that do not start at a maximum or the midline.
- Size: L

### G6. Unit 1 topics missing or thin
- Severity: Medium
- Kind: missing topic
- Official: 1.11 long division, slant asymptotes, binomial theorem; 1.13 assumptions, domain restrictions, piecewise models; 1.14 building models, inverse proportion, regression; 1.4 extrema and inflection points; 1.5 even and odd functions; 1.2 rate of change at a point.
- App: 0 hits for binomial, Pascal, inflection, even or odd, piecewise models, proportional and restrict. Division is by an exact factor only. Slant asymptotes are named in 7 questions and never found.
- Suggested work: families for each. Use them to replace most of `polynomials`.
- Size: M

### G7. Unit 2 topics missing or thin
- Severity: Medium
- Kind: thin topic
- Official: 2.13 inequalities; 2.5 and 2.14 models from two points, base e, regression; 2.3 and 2.11 function properties; 2.7 composition from graphs. Details for 2.3 to 2.7 unconfirmed.
- App: no inequalities. e appears in 23 equation or evaluation items, never in a model. Composition is by formula or table only (33). Log graphs appear only as distractors.
- Suggested work: families for each.
- Size: M

### G8. Below-level and out-of-scope material
- Severity: Medium
- Kind: level
- Official: the course assumes algebra fluency. Law of Sines and Cosines and series sums are not in the topic text I read. Trigonometry is in radians.
- App: `polynomials` (108) is FOIL, common factors and evaluation, and its lesson teaches FOIL. `triangle_laws` 32, `series` 27, degree-mode questions 60, tangent 45. "Hard" includes subtracting polynomials (polynomials-hard-b0019) and log₂16 − log₂2 (logarithms-hard-b0010).
- Suggested work: retire or relabel these and rebuild hard tiers as multi-step.
- Size: M

### G9. Stimulus mix
- Severity: Medium
- Kind: stimulus
- Official: about 7 of 24 sample questions show a graph, 3 a table, one has graphs as choices. Non-analytical functions are 15–25% of the section.
- App: figures 236 (14.6%, confirming the roadmap), tables 122 (7.6%). Unit 3 has no tables and 22 sinusoid graphs. Choices are never graphs.
- Suggested work: tables of periodic data, more sinusoid and log graphs, graph choices.
- Size: M

### G10. Repeated questions
- Severity: Low
- Kind: other
- Official: project rule 5, no question twice.
- App: 60 exact repeats of prompt and stimulus. `inverse_trig_equations` has 79 distinct of 108, `unit_circle_trig` 88 of 108.
- Suggested work: widen the value pools; de-duplicate.
- Size: S

### G11. Polish and tells
- Severity: Low
- Kind: appropriateness
- Official: American English, correct notation.
- App: British spellings (centre 33, labelled 21, neighbouring 16, behaviour 7, modelling 3, "organised"). "r = 1sec θ" (polar-functions-hard-q06). ASCII hyphens for negatives in 154 questions. "after 1 years". A broken explanation in function-composition-inverses-medium-q03. The right number is a middle value in 67% of 545 numeric questions. 185 wrong-answer notes are generic ("small arithmetic slip"). Unit 4's status is not stated.
- Suggested work: a clean-up pass, and one line in the description on Unit 4.
- Size: S

## Outside the specification, wrong or unsuitable
- Wrong keys: the 7 questions in G1.
- Outside: `triangle_laws` (for example unit-circle-trig-medium-q09), `series` (sequences-hard-b0023), two-term recursions (sequences-medium-b0018).
- Nothing unsuitable for a teenager.

## Sample read
Beyond the pack I read about 200 questions over all 15 skills and three tiers, and 8 lessons. I recomputed 278 trigonometry and polar keys and about 65 table questions by script; only G1 failed. Graph questions agreed with their figure data in the roughly 30 I worked. Wrong answers are mostly believable slips; a few are not (a side of length −8, unit-circle-trig-easy-b0018). Explanations are correct but one line long. Lessons are sound and short; the three tiers of a skill share one teaching card.

## Not checked
- Rendered figures: I read figure data and alt text, not the drawn images.
- About 1,100 questions were not read individually.
- The calculator-capability list, the essential knowledge of Topics 2.1–2.10, and whether Bluebook supplies a calculator.
- The official sample questions, seen only in summary.
