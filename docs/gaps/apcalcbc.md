# AP Calculus BC (`apcalcbc`)

**Specification read:**
- AP Calculus AB and BC Course and Exam Description (CED), https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf, cover "Effective Fall 2020", © 2026 copy with the 2026-27 exam overview.
- CED clarifications, effective Fall 2026, https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-bc-course-and-exam-description-clarifications-effective-fall-2026.pdf (Part A 30 → 29 questions, 60 → 62 minutes; Part B 15 → 13, 45 → 38 minutes; content unchanged).
- AP Calculus BC course and exam pages, https://apcentral.collegeboard.org/courses/ap-calculus-bc and `/exam` (exam 10 May 2027, hybrid digital in Bluebook).
- Everything opened; the CED was read through a summarizing fetch, not page by page.

## Verdict
The AB-shared material is sound and the timed test already uses the May 2027 counts. The BC-only third is the weak part: Unit 10 carries half its official weight and Unit 9 is short too, several assessed topics have no question at all (integral and comparison tests, Taylor polynomials away from 0, calculus on power series, second derivatives of parametric curves, polar derivatives), and "hard" BC items are one-step. Four items with a broken answer set were found.

## Coverage against the official outline
BC multiple-choice weights from the CED. Every app skill has 96 questions.

| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Limits and Continuity | 5–10% | limits_estimating, limits_algebraic, continuity, limits_infinity | 15.4% | over-weighted |
| 2 Differentiation: Definition | 5–10% | derivative_definition, derivative_rules | 7.7% | good |
| 3 Composite, Implicit, Inverse | 5–10% | chain_rule, implicit_inverse | 7.7% | good |
| 4 Contextual Applications | 5–10% | motion_rates, related_rates, linearization_lhopital | 11.5% | slightly over |
| 5 Analytical Applications | 10–15% | mvt_extrema, curve_analysis | 7.7% | under |
| 6 Integration and Accumulation | 15–20% | riemann_accumulation, fundamental_theorem, substitution, integration_techniques | 15.4% | good; BC parts thin |
| 7 Differential Equations | 5–10% | slope_fields_modeling, separable_equations, euler_logistic_arc | 11.5% | slightly over |
| 8 Applications of Integration | 5–10% | average_value_motion, integral_area_volume | 7.7% | good; arc length (8.13) filed under Units 7 and 9 |
| 9 Parametric, Polar, Vector | 10–15% | parametric_vector, polar_calculus | 7.7% | under; 9.2 and polar derivatives missing |
| 10 Infinite Sequences and Series | 15–20% | series_convergence, power_series | 7.7% | under by half; thin |

## Gaps

### G1. Series and Unit 9 under-weighted, in the bank and in the timed test
- Severity: High
- Kind: weighting
- Official: Unit 10 15–20%, Unit 9 10–15%, Unit 5 10–15%, Unit 1 5–10% (CED exam overview).
- App: 7.7%, 7.7%, 7.7%, 15.4%. `lib/domain/services/timed_test.dart` draws both modules at random from the one `calculus` domain, so a 42-question test has about 3 series questions (official 6 to 8) and 6 or 7 on limits (official 2 to 4).
- Suggested work: per-unit quotas for the timed test; raise Unit 10 to four skills and Unit 9 to three.
- Size: M

### G2. Convergence tests absent
- Severity: High
- Kind: missing topic
- Official: 10.1 partial sums, 10.4 integral test, 10.6 comparison and limit comparison tests, 10.8 ratio test; the CED names these as the assessed tests.
- App: zero hits for "integral test" or "comparison" in questions and lessons; in questions "partial sum" appears only inside error-bound prompts. The ratio test is needed only to reject options such as ∑ n!/2ⁿ in `se_tests` (28 questions) and no explanation applies it. `series_convergence` has 13 templates; 26 of its 96 prompts are repeats.
- Suggested work: a family for each named test; partial sums from a formula or table.
- Size: M

### G3. Taylor and power-series work stops at recognizing Maclaurin series
- Severity: High
- Kind: missing topic
- Official: 10.11 Taylor polynomials and approximating values, 10.12 Lagrange bound, 10.13 interval of convergence, 10.14 Taylor series, 10.15 new series by differentiating, integrating or algebra.
- App: no question centered anywhere but 0 (zero hits "about x = a", a ≠ 0), none that builds or evaluates a Taylor polynomial, none that differentiates or integrates a series. Lagrange: one template, 8 questions. Interval of convergence: 9 questions, all ∑(x − a)ⁿ/(n·bⁿ), every key of the form a − b ≤ x < a + b (for example `apcalcbc-calc-power-series-hard-q06`), a give-away.
- Suggested work: new families; vary endpoint behavior.
- Size: M

### G4. Unit 9: second derivatives and polar derivatives missing
- Severity: High
- Kind: missing topic
- Official: 9.2 d²y/dx² for parametric curves; 9.7 differentiating in polar form.
- App: zero questions on either. Of 96 `polar_calculus` questions, 37 are precalculus conversions or naming a graph and 15 are non-polar arc-length set-ups; polar area is well covered (44, 17 with graphs). Area between two polar curves (9.9): 7 set-up items. Vector motion is polynomial only.
- Suggested work: families for 9.2 and 9.7; cut conversions to a few.
- Size: M

### G5. No free response
- Severity: High
- Kind: format
- Official: Section II, 6 questions, 90 minutes, 50% of the score.
- App: none; the roadmap says so.
- Suggested work: multi-part multiple-choice sets on one stem (table, graph of f′, particle in the plane, series), with self-check scoring notes.
- Size: L

### G6. Part B has no calculator-active questions
- Severity: Medium
- Kind: format
- Official: Part B, 13 questions, graphing calculator required, 15% of the score.
- App: the Part B module draws from the same pool; no question mentions a calculator and every answer is exact.
- Suggested work: tagged calculator families (distance from speed, polar area, intersections) with decimal answers, used only in Part B.
- Size: M

### G7. Answer sets with two correct or duplicate options
- Severity: Medium
- Kind: accuracy
- Official: one correct answer among four options.
- App: `apcalcbc-calc-derivative-rules-hard-q03` ("6e¹" keyed, "6e" also offered); `apcalcbc-calc-derivative-rules-hard-b0019` ("2e¹" and "2e"); `apcalcbc-calc-euler-logistic-arc-easy-b0014` (√(1 + e²ˣ) keyed, √(1 + (eˣ)²) also offered); `apcalcbc-calc-integration-techniques-medium-q05` (two wrong options are identical).
- Suggested work: compare options by value in the generator.
- Size: S

### G8. Hard tier is not hard in BC-only skills
- Severity: Medium
- Kind: level
- Official: Part A allows about two minutes a question; the comparison with real hard items is my judgement.
- App: labeled hard: "(−1)ⁿ/n³ converges absolutely" (`apcalcbc-calc-series-convergence-hard-q09`), x² + y² = 4 as r = 2 (`apcalcbc-calc-polar-calculus-hard-b0014`), reading a carrying capacity (`apcalcbc-calc-euler-logistic-arc-hard-b0002`).
- Suggested work: multi-step hard items.
- Size: M

### G9. BC topics of Units 6 to 8 on narrow templates
- Severity: Medium
- Kind: thin topic
- Official: 6.11, 6.12, 6.13, 7.5, 8.13.
- App: parts 42 (never ln x, repeated parts or a numeric definite integral; the f, g table items are good); partial fractions 33, constant numerators only; improper integrals 21, only 1/xᵖ and e^(−kx); Euler 23, three linear equations; logistic 52, well covered.
- Suggested work: two or three more templates per topic.
- Size: M

### G10. Lessons do not teach the error bounds
- Severity: Low
- Kind: other
- Official: 10.10 and 10.12.
- App: 21 `error_bounds` questions; no lesson contains "Lagrange" or "error". Each skill repeats one card over three tiers.
- Suggested work: an error-bound screen; tier-specific worked examples.
- Size: S

### G11. Notation, spelling, labels
- Severity: Low
- Kind: appropriateness
- Official: standard notation; American English.
- App: "3/2t²" for (3/2)t² (8 prompts, such as `apcalcbc-calc-parametric-vector-easy-b0005`); "n^2" beside superscripts (133 prompts); "1cos x", "t² − 1t". British "labelled" in 39 prompts, "cancelling" in 11 explanations, "centre", "levelling" in alt text. Subskills `lhopital` and `lhospital` are one topic.
- Suggested work: fix the formatters; merge the labels.
- Size: S

## Outside the specification, wrong or unsuitable
The four items in G7. Polar–rectangular conversion (25 questions) is prerequisite knowledge. Nothing unsuitable for teenagers.

## Sample read
Beyond the pack: about 150 questions, one or two per template, from all six BC-only skills; 40 from the twenty shared skills over the three tiers; 14 lessons. Answers were worked for the questions read, and 120 BC answers were recomputed by script: no wrong key apart from G7. Wrong answers are believable, graph items resemble the exam's, key positions are balanced. Explanations are correct but often one line.

## Not checked
The other 2,300 questions; rendered figures (alt text only); the app on a device; the CED page by page; the Calculus AB subscore.
