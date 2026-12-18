# AP Calculus AB (`apcalcab`)

**Specification read:**
- AP Calculus AB and BC Course and Exam Description, https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf (cover "Effective Fall 2020"; copy carries the 2026-27 exam numbers).
- CED clarifications, https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-bc-course-and-exam-description-clarifications-effective-fall-2026.pdf (effective fall 2026).
- AP Calculus AB Exam page, https://apcentral.collegeboard.org/courses/ap-calculus-ab/exam, and the student page https://apstudents.collegeboard.org/courses/ap-calculus-ab/assessment (2026-27; exam 10 May 2027).
- Everything opened. A last look-up of individual topic statements was cut short, so the placement of a^x and log_a x derivatives is unconfirmed.

## Verdict
The content is accurate and follows the AB unit list, with no BC-only material: 978 keyed answers were re-worked by machine and none was wrong. The timed test already uses the May 2027 counts (29 in 62 minutes, 13 in 38). It is incomplete in three ways that matter: nothing practices calculator-active work, several scored topics have no questions (trig derivatives beyond sin and cos, volumes about the y-axis or other lines, area in terms of y), and Unit 1 is over-weighted while Unit 5 is under-weighted.

## Coverage against the official outline
| Official unit | Official weight (MC) | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Limits and Continuity | 10–15% | limits_estimating, limits_algebraic, continuity, limits_infinity | 20% (384) | Over-weighted; coverage good |
| 2 Differentiation: Definition and Basic Rules | 10–15% | derivative_definition, derivative_rules | 10% (192) | Good, but 2.10 missing |
| 3 Composite, Implicit, Inverse | 5–10% | chain_rule, implicit_inverse | 10% (192) | Thin chain rule variety |
| 4 Contextual Applications | 10–15% | motion_rates, related_rates, linearization_lhopital | 15% (288) | Good |
| 5 Analytical Applications | 15–20% | mvt_extrema, curve_analysis | 10% (192) | Under-weighted; optimization thin |
| 6 Integration and Accumulation | 15–20% | riemann_accumulation, fundamental_theorem, substitution | 15% (288) | Good; 6.3 and 6.10 missing |
| 7 Differential Equations | 5–10% | slope_fields_modeling, separable_equations | 10% (192) | Adequate; separable forms thin |
| 8 Applications of Integration | 10–15% | average_value_motion, integral_area_volume | 10% (192) | Thin on volume and area variants |

## Gaps

### G1. No calculator-active practice
- Severity: High
- Kind: format
- Official: Section I Part B (13 questions, 15% of the score) needs a graphing calculator for some questions; the CED expects graphing, solving equations, numerical derivatives and numerical integrals, with answers to three decimals.
- App: Part B of the timed test draws from the same pool as Part A. No prompt mentions a calculator and no answer is a decimal approximation.
- Suggested work: a question family tagged for Part B (integrands with no elementary antiderivative, intersections found numerically, distance as an integral of |v|), with a notice to use one's own calculator.
- Size: L

### G2. Free response not trained
- Severity: High
- Kind: format
- Official: Section II is 6 questions and 50% of the score, where justification counts for 35–60% and notation for 10–25%.
- App: none (known limit in the roadmap).
- Suggested work: multi-part sets on one stimulus in the usual free-response types (rates, table, graph of f′, particle, area and volume, differential equation), self-scored against a point checklist.
- Size: L

### G3. Unit weights and timed-test draw
- Severity: Medium
- Kind: weighting
- Official: unit weights as in the table above.
- App: every skill has 96 questions, so Unit 1 is 20% and Unit 5 is 10%. `lib/domain/services/timed_test.dart` draws at random from the whole domain, so a mock test follows those shares.
- Suggested work: draw the timed test by unit quota; add a third Unit 5 skill.
- Size: M

### G4. Unit 8 variants missing
- Severity: Medium
- Kind: missing topic
- Official: 8.5 (area in terms of y), 8.7–8.8 (square, rectangle, triangle, semicircle cross sections), 8.9–8.12 (discs and washers about the x- or y-axis and other lines).
- App: every revolution is about the x-axis with y = kx or k√x; washers appear in 2 questions (e.g. `apcalcab-calc-integral-area-volume-hard-q03`); no triangle or rectangle cross sections; no integral in y.
- Suggested work: new families for each variant, including "which integral gives the volume" set-up questions with a figure.
- Size: M

### G5. Derivative and antiderivative techniques missing
- Severity: Medium
- Kind: missing topic
- Official: 2.10 (tan, cot, sec, csc), 3.1 and 3.5 (chain rule with any function type, choosing procedures), 3.6, 6.10 (long division, completing the square).
- App: no derivative of tan, sec, csc or cot; chain rule only for e^(kx), ln(…) and powers of polynomials; no product-with-chain combinations; no implicit second derivative; nothing for 6.10. No a^x or log_a x (official placement unconfirmed).
- Suggested work: extend `dv_transcendental`, `ch_*` and `in_antideriv_forms`.
- Size: M

### G6. Unit 5 thin topics
- Severity: Medium
- Kind: thin topic
- Official: 5.2 (Extreme Value Theorem), 5.10–5.11 (optimization), 5.12 (implicit relations).
- App: optimization has 16 questions from 3 templates (rectangle, fence by a river, x + a/x); the Extreme Value Theorem is never named; 5.12 has nothing.
- Suggested work: more optimization contexts (box, cost, distance), theorem-hypothesis questions, tangent behavior of implicit curves.
- Size: M

### G7. Integrals and derivatives in context, with units
- Severity: Medium
- Kind: skills
- Official: 4.1, 6.1, 8.3; Practice 3 (justification) is 10–20% of the multiple choice.
- App: 8 questions ask for units, all of a derivative; none asks what a definite integral of a rate means. The 17 table Riemann sums use a bare f, never a measured rate. Tables appear in 7 of 20 skills, none in Units 4, 7 or 8. Only 4 prompts ask what "must be true".
- Suggested work: tables of time against rate with Riemann-sum, meaning and units questions; items on which theorem justifies a conclusion.
- Size: M

### G8. Notation is spelled out in words
- Severity: Medium
- Kind: format
- Official: the exam writes limits and integrals in symbols; 6.3 covers summation notation and a limit of Riemann sums as a definite integral.
- App: 337 prompts say "the limit of … as x approaches" and 263 say "the integral of … from"; no prompt uses ∫ or lim, and 6.3 has no questions.
- Suggested work: render standard notation; add a 6.3 family.
- Size: M

### G9. Hard tier is uneven
- Severity: Medium
- Kind: level
- Official: harder items combine ideas or representations.
- App: graph families reach exam level (`apcalcab-calc-mvt-extrema-hard-b0012`), but many analytic "hard" items are routine: `apcalcab-calc-derivative-rules-hard-q05` (derivative of 7√x), `apcalcab-calc-curve-analysis-hard-q01`.
- Suggested work: re-tier; write multi-step hard templates.
- Size: M

### G10. Unit 7 and related rates variety
- Severity: Low
- Kind: thin topic
- Official: 7.6–7.7, 4.4–4.5.
- App: separable equations are only dy/dx = ky, x/y or a function of x; related rates are computed for six set-ups (ladder, circle, sphere, square, cube, two cars).
- Suggested work: add dy/dx = xy and y² with expression answers; cone and shadow problems.
- Size: S

### G11. Weak wrong answers and lessons
- Severity: Low
- Kind: other
- Official: not applicable.
- App: 348 of 5,760 wrong options carry a generic note ("small arithmetic slip"); some are filler, as in `apcalcab-calc-separable-equations-easy-q05` (2000 against 1999 and 1997). Lessons are 20 texts repeated for three tiers; none mentions the squeeze theorem, which 26 questions use. 37 questions are exact duplicates of another.
- Suggested work: replace filler options; write tier-specific lessons.
- Size: M

## Outside the specification, wrong or unsuitable
- No wrong key found. No BC-only content found.
- `apcalcab-calc-average-value-motion-hard-b0006`: the keyed answer is −13 kilograms of sand, and all four options are negative. `…-hard-q07`: the rate at which customers "enter" is negative for part of the interval.
- Wording: "1 liters per hour" (`…average-value-motion-hard-q03`), "4x − 1ln x" (`…derivative-rules-medium-b0003`), "the amount" for an oven temperature (`…motion-rates-medium-b0010`); IVT option notes say "exactly one solution" for "at least one".
- British spelling, about 80 instances: "labelled" (47), "cancelling", "Maximise", "Optimisation".

## Sample read
Beyond the pack I read about 150 questions by hand, from all 20 skills and all three tiers, and 14 lessons. I also re-computed 978 keyed answers (limits, derivatives, integrals, tables, piecewise-linear graphs, related rates); all agreed. Wrong options mostly come from real errors (exceptions in G11). Tiers usually use different templates (see G9). Explanations are correct but brief; a few only state the result.

## Not checked
- Figures were judged from their alt text, not viewed as drawn.
- About 940 questions were neither read nor machine-checked, including graph questions with semicircles and most area and volume items.
- Topic-level CED wording for 3.1, 5.12 and 6.10 was taken from topic titles only.
- Flutter rendering and the score estimate were not examined.
