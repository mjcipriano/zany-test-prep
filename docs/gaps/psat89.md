# PSAT 8/9 (`psat89`)

**Specification read:**
- *Assessment Framework for the Digital SAT Suite*, version 4.0, September 2026: https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf (Tables 2, 9, 10, 15, 18; sections 2.2.3, 2.3, 3.5, 4.4.1; Appendix B).
- *How the PSAT 8/9 Is Structured*, *The PSAT 8/9 Reading and Writing Section*, *The PSAT 8/9 Math Section* (satsuite.collegeboard.org, undated, read December 2026).
- *Digital SAT Suite Specifications Overview* (2022), for the calculator and reference sheet only.
- The framework was read as extracted text in parts; Appendix B's three per-test columns could not always be told apart, so points resting on it alone are marked "unconfirmed". The Math web page lists circles, trigonometry and margin of error; the framework says the PSAT 8/9 does not assess them. I followed the framework.

## Verdict
This is the SAT bank cut down, not a PSAT 8/9 bank: the skill tree is identical, all 76 passages are also in `sat`, and 88% of Math prompts match SAT templates. Timing, module sizes and the 240-1440 scale are right. What matters most: the Reading and Writing pool is 70% grammar, so reading is badly under-practiced, and Math carries topics the PSAT 8/9 does not test while giving Algebra half its official weight. Nothing unsuitable for a 13-year-old was found.

## Coverage against the official outline
| Official domain | Official weight | App skills | App share | Judgement |
|---|---|---|---|---|
| R&W: Information and Ideas | ~26% | main_idea, inferences, command_of_evidence (56 each), quantitative_evidence (282) | 14.2% | thin |
| R&W: Craft and Structure | ~28% | words_in_context, text_structure_purpose (56 each), cross_text_connections (42) | 4.9% | thin |
| R&W: Expression of Ideas | ~20% | transitions (258), rhetorical_synthesis (33), concision (48) | 10.7% | thin |
| R&W: Standard English Conventions | ~26% | eight grammar skills (2,232) | 70.3% | over-weighted |
| Math: Algebra | ~42.5% | linear_equations, linear_inequalities, systems_of_equations, word_problems, absolute_value | 23.4% | under-weighted |
| Math: Advanced Math | ~20% | functions, quadratics, polynomials, exponents_radicals, exponential, nonlinear_equations | 28.1% | over-weighted, part off-spec |
| Math: Problem-Solving and Data Analysis | ~25% | eight skills (1,428) | 37.2% | over-weighted, part off-spec |
| Math: Geometry (no trigonometry) | ~12.5% | area_volume, angles_polygons (180 each), right_triangles, circles, trigonometry (24 each) | 11.2% | share fine, mix wrong |

## Gaps
### G1. Reading and Writing is 70% grammar
- Severity: High
- Kind: weighting
- Official: four domains of roughly equal size (Table 10).
- App: 2,232 of 3,175 questions are conventions. Timed modules draw at random by difficulty only (`lib/domain/services/timed_test.dart`), so a 27-question module holds about 19 grammar questions and 1 Craft and Structure question.
- Suggested work: domain quotas in the timed test now; grow the reading skills.
- Size: S for quotas, L for content

### G2. Reading question forms differ from the real test
- Severity: High
- Kind: format
- Official: Words in Context mostly fills a blank; Inferences completes a text; evidence questions use findings, hypotheses and quoted lines, including poetry; one question per passage (3.5.1, 3.5.2).
- App: no prompt contains "logical and precise", "logically completes" or "according to the text"; no poetry. 56 passages each carry five questions.
- Suggested work: new families for those forms with many more short passages.
- Size: L

### G3. Math topics the PSAT 8/9 does not test
- Severity: High
- Kind: level
- Official: no rational or radical equations, no trigonometry, no circle skills, no margin of error or experiment claims (4.4.1, Table 18).
- App: about 246 questions: families `ne_rational` 38, `ne_radical` 36; `trigonometry` 24; 11 circle-theorem items; 137 of `statistical_inference`. Lessons teach them, and `exam.yaml` claims the hardest material is left out. Unconfirmed further exclusions (Appendix B): standard deviation (34), special right triangles, transversals and similarity, discriminant, composition, rational expressions, x⁴ equations.
- Suggested work: exclude these families from `psat89`; confirm the unconfirmed list against the PDF.
- Size: M

### G4. Algebra under-weighted
- Severity: Medium
- Kind: weighting
- Official: Algebra about 42.5%, 16-18 of 40 scored questions.
- App: 23.4%, or 18.8% without `absolute_value`. Linear-function interpretation is thin (`le_interpret` 5, `le_line_equation` 3).
- Suggested work: Math quotas; more linear modeling and interpretation.
- Size: M

### G5. Tiers barely differ
- Severity: Medium
- Kind: level
- Official: modules mix easy to hard; module 2 is harder or easier (2.2.3).
- App: the same families fill every tier; "hard" includes `psat89-math-polynomials-hard-q19` and `psat89-math-functions-hard-q10`, while easy includes radical equations. 82 duplicate groups span tiers. Hard is not SAT-hard; it is often easy.
- Suggested work: assign difficulty by steps and structure. The roadmap note is right, but topics were never trimmed.
- Size: M

### G6. Quantitative evidence: tables only, loose percent wording
- Severity: Medium
- Kind: stimulus
- Official: a short text with a table, bar graph or line graph (2.3).
- App: 282 questions, all tables, none with a passage. 59 call a percentage-point gap "percent" (`psat89-rw-quantitative-evidence-hard-q12`).
- Suggested work: add bar and line graphs and a framing text; say "percentage points".
- Size: M

### G7. Math graphics are narrow
- Severity: Medium
- Kind: stimulus
- Official: xy-plane graphs, data displays and geometric figures; histograms, dot plots and box plots for one-variable data (unconfirmed for the last).
- App: 261 figures: 180 scatterplots, the rest triangles, rectangles, boxes and circles. `angles_polygons` has none; "graphs" subskill items are tables.
- Suggested work: line and parabola graphs, data displays, angle diagrams.
- Size: L

### G8. Conventions are single sentences, some off-spec
- Severity: Medium
- Kind: format
- Official: two testing areas, Boundaries and Form, Structure, and Sense, each in a short text (3.5.4).
- App: 73% of grammar and transition stems are 15 words or fewer. Families for hyphens, quotation punctuation, who/whom, "DELETE it" and the whole `concision` skill (48) are not in the framework text read (unconfirmed).
- Suggested work: favor the passage families; retire the off-spec ones.
- Size: M

### G9. Rhetorical synthesis is thin
- Severity: Medium
- Kind: thin topic
- Official: one of two Expression of Ideas skills; the sample has five notes.
- App: 33 questions with three notes each.
- Suggested work: about 150 more with four or five notes.
- Size: M

### G10. Typed answers, calculator, reference sheet
- Severity: Low
- Kind: format
- Official: about 25% of Math is student-produced; graphing calculator and formula sheet throughout.
- App: typed answers exist (367, 9.6% of Math, none negative, absent from eight skills); no calculator or sheet. About 15% of the Math format is under-practiced.
- Suggested work: raise the share to 25%; add a formula screen.
- Size: S

### G11. Template defects and repeats
- Severity: Low
- Kind: accuracy
- Official: one defensible answer.
- App: see next section; 302 surplus exact-duplicate prompts in 133 groups.
- Suggested work: fix templates, deduplicate.
- Size: S

## Outside the specification, wrong or unsuitable
- `psat89-math-data-analysis-hard-b0018`: no store's year 1 exceeds year 2; key is the store with zero difference.
- `psat89-rw-modifiers-hard-b0006`: choice C is also defensible.
- `psat89-math-two-way-tables-easy-b0030`: garbled "were full" wording (7 items).
- `psat89-math-nonlinear-equations-medium-b0018`: the only positive option is the answer (7 items).
- `psat89-math-statistical-inference-hard-b0012`: households and "members" mixed (5 items).
- `psat89-math-data-analysis-easy-q06`: "a age". `psat89-math-exponential-easy-b0039`: "a count of 2 dollars".
- `angles_polygons` diagonal counts (22) are on no SAT Suite test.
- Unsuitable for ages 13 to 15: none found. American English throughout.

## Sample read
About 150 questions beyond the pack (every Math section, all reading skills, 30 grammar families) and 8 lessons. Passages are original, accurate where checked (Anning, Snow) and well written; my rough readability estimate puts them at grades 4 to 12, median 9. 22 of 56 exceed 150 standard words. Math keys I reworked were right apart from those listed. Reading distractors are weak at easy and in cross-text pairs. The shortest choice is correct in 44-48% of agreement items. Explanations are short but usable; every choice has a rationale. Lessons are clear.

## Not checked
- Appendix B column by column; the items marked unconfirmed.
- Official practice tests, so difficulty was judged from the framework only.
- The score curve, the app on a device, and the bundled `assets/content` copy.
- Roughly 6,800 questions were not read; counts come from scripts over tags and prompts.
