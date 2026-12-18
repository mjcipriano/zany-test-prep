# Digital SAT (`sat`)

**Specification read:**
- *Assessment Framework for the Digital SAT Suite*, Version 4.0, September 2026, https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf. In force for 2026-27; its change log lists no change to SAT structure or content since v3 (2024).
- "How the SAT Is Structured", https://satsuite.collegeboard.org/sat/whats-on-the-test/structure (undated; copy retrieved 17 Dec 2026).
- Nothing failed to open. The PDF was read as extracted text. It gives counts per domain, not per skill.

## Verdict
The test shell is right: 27 questions/32 minutes and 22/35 per module match, module 2 adapts and says so, and typed answers exist. The content is badly out of proportion. 82% of Reading and Writing is sentence grammar; the three domains that form about 74% of the real section hold 18% (7% without table items). The practice test draws by difficulty only, so about 44 of its 54 questions are grammar. Math is broad in Algebra, Advanced Math and data, but circles, right triangles and trigonometry have 72 questions in 17,700, and "hard" is mostly medium.

## Coverage against the official outline

| Official domain | Official weight | App skills | App share of section | Judgement |
|---|---|---|---|---|
| R&W: Information and Ideas | ≈26% (12–14 q) | main_idea, inferences, command_of_evidence (84 each); quantitative_evidence (1,572) | 12.3%; 1.7% without tables | thin (text); tables over-weighted |
| R&W: Craft and Structure | ≈28% (13–15) | words_in_context 84, text_structure_purpose 84, cross_text_connections 42 | 1.4% | thin |
| R&W: Expression of Ideas | ≈20% (8–12) | transitions 498, rhetorical_synthesis 33, concision 48 | 3.9% | thin |
| R&W: Standard English Conventions | ≈26% (11–15) | eight grammar skills (12,252) | 82.4% | over-weighted |
| Math: Algebra | ≈35% (13–15) | linear_equations, linear_inequalities, systems_of_equations, word_problems, absolute_value | 23.7% | good, under-weighted |
| Math: Advanced Math | ≈35% (13–15) | functions, quadratics, polynomials, exponents_radicals, nonlinear_equations, exponential | 28.5% | good |
| Math: Problem-Solving and Data Analysis | ≈15% (5–7) | eight skills (6,708) | 37.9% | over-weighted |
| Math: Geometry and Trigonometry | ≈15% (5–7) | area_volume 840, angles_polygons 840, circles 24, right_triangles 24, trigonometry 24 | 9.9% | thin |

## Gaps

### G1. Practice test is four-fifths grammar
- Severity: High
- Kind: weighting
- Official: each module mixes the four domains in the shares above, grouped by domain (Tables 9–10).
- App: `TestAssembler.buildModule` (`lib/domain/services/timed_test.dart`) fills adaptive modules by difficulty only. Expected per 54 questions: 44.5 conventions, 5.7 table items, 2.1 expression, 0.9 text-based Information and Ideas, 0.8 Craft and Structure.
- Suggested work: per-domain quotas for adaptive modules (linear modules already have quotas); order by domain.
- Size: S, but needs G2–G3 content

### G2. Reading questions are few and in an older style
- Severity: High
- Kind: thin topic
- Official: about half the section. Each question has its own text of 25–150 six-character words. Usual forms: a blank for the most logical and precise word, a logical completion, a finding that would support or weaken a claim. Literature is excerpted from published works, verse and drama included (ch. 3).
- App: 462 questions on 84 passages (each reused by five skills) and 20 short pairs (the roadmap says 29). Zero hits for "logical and precise", "logically completes", "if true", verse or drama. Passages run 133–199 words. Vocabulary items test everyday words (`sat-rw-words-in-context-easy-b0014`, "died"). Pairs summarize opinion debates and have extreme wrong answers (`sat-rw-cross-text-connections-hard-q01`).
- Suggested work: 600+ single-question texts of 60–120 words with current stems, academic vocabulary, public-domain prose and verse.
- Size: L

### G3. Rhetorical synthesis has 33 questions
- Severity: High
- Kind: thin topic
- Official: one of two Expression of Ideas skills (8–12 questions together).
- App: 33 items of three notes; wrong options are off-topic definitions (`sat-rw-rhetorical-synthesis-easy-q05`).
- Suggested work: note sets of 4–6 notes with goals such as contrast, similarity, unfamiliar audience; on-topic wrong options.
- Size: M

### G4. Circles, right triangles and trigonometry barely present
- Severity: High
- Kind: thin topic
- Official: two of four Geometry and Trigonometry testing points, including radians, the unit circle and circle equations (App. B).
- App: 24 questions each (0.4% of Math, about 0.2 per practice test); radians 3, circle equations 2, unit circle 0. `angles_polygons` has 840 items and no figure.
- Suggested work: generators with figures for similar and special right triangles, complementary-angle sine and cosine, arcs and sectors in radians, circle equations.
- Size: M

### G5. Math shares differ from the test
- Severity: Medium
- Kind: weighting
- Official: 35/35/15/15.
- App: 24/28/38/10, so about 17 data questions per 44 instead of 5–7. `absolute_value` alone has 840.
- Suggested work: the G1 quotas.
- Size: S

### G6. Typed answers at a third of the official share
- Severity: Medium
- Kind: format
- Official: about 25% of Math (8–12 of 40 scored) in every domain; negatives and rounded or truncated decimals are accepted (Table 20, §5.1.15). This is the SAT's only non-multiple-choice format (the essay is optional, school-day only, outside the total score).
- App: 1,568 (8.9%, about 4 per test); none in eight skills, including all the G4 skills; no negative answers. `AnswerChecker` marks 0.6667 wrong for 2/3 (156 items, e.g. `sat-math-two-way-tables-hard-b0182`).
- Suggested work: 5–6 per module; typed variants in the missing skills; accept four-digit decimals.
- Size: M

### G7. Almost no graphs
- Severity: Medium
- Kind: stimulus
- Official: Math uses xy-plane graphs, dot plots, histograms, bar and line graphs; R&W uses tables, bar graphs and line graphs.
- App: scatterplots (840) and simple shapes (241) only. Zero hits for box plot, histogram, dot plot, bar graph, line graph. All 1,572 quantitative-evidence items are a table with a one-line claim.
- Suggested work: function graphs; dot plots, histograms, box plots; bar and line graphs for R&W.
- Size: L

### G8. Hard is mostly medium; lessons do not differ by tier
- Severity: Medium
- Kind: level
- Official: the second module can be harder on average (§2.2.3).
- App: hard items include 3x − 9 = −11 (`sat-math-linear-equations-hard-b0256`) and f(−5) (`sat-math-functions-hard-b0126`). Truly hard families exist (`sat-math-systems-of-equations-hard-b0101`). All 42 skills use one teaching text for all three tiers.
- Suggested work: re-tier; add parameter, equivalent-form and multi-step families; write hard lessons.
- Size: L

### G9. Grammar and transition items lack a text
- Severity: Medium
- Kind: format
- Official: every question sits in a 25–150 word text; graphic questions need no calculation.
- App: grammar stems have a median of 12 words. Unofficial forms: "DELETE it" (63), "contains a comma splice", whole-sentence choices. `qe_percent_change` (191) is arithmetic.
- Suggested work: wrap stems in 2–4 sentence texts; retire unofficial forms.
- Size: M

### G10. Arguable keys and template defects
- Severity: Medium
- Kind: accuracy
- Official: one defensible answer.
- App: see the next section.
- Suggested work: fix the listed families; add automated checks.
- Size: M

### G11. No calculator, reference sheet or format teaching
- Severity: Low
- Kind: other
- Official: built-in graphing calculator and formula sheet throughout Math (§2.2.7.2).
- App: lessons never mention calculators, typed answers or modules.
- Suggested work: a format lesson and a reference-sheet screen.
- Size: S

## Outside the specification, wrong or unsuitable
- Not listed testing points (App. B): `parallel_structure` (1,572), pronoun case and who/whom (`pronouns`, 1,572), hyphens (295), quotation punctuation (83), `concision` (48); polygon diagonals (92), counting (94), geometric probability (85).
- Second defensible answer: `vt_reported` (180; half are "X said that the train ___ late" with a new name; "will open" is also standard in `sat-rw-verb-tense-easy-q16`); `sat-rw-verb-tense-medium-b0369`; `sat-rw-transitions-medium-b0058` ("Because" fits).
- Garbled text: "input 0" (39, `sat-math-functions-hard-q05`); "did NOT meet the condition (attended the workshop)" (77); sign errors in explanations (117, `sat-math-nonlinear-equations-hard-b0191`); wrong units (`sat-math-word-problems-hard-q14`).
- Give-aways and impossible contexts: negative counts as options (`sat-math-absolute-value-hard-b0025`); 49 miles in 4 hours at 5 mph (`sat-math-systems-of-equations-hard-b0204`); negative heart rates (`sat-math-scatterplots-hard-b0087`); nonsense sentences (`sat-rw-pronouns-hard-b0044`).
- Nothing unsuitable for teenagers.

## Sample read
About 330 questions beyond the pack (every generator family in every skill, all tiers) and 11 lessons. Reading passages are original, varied and well written, with sound keys. The roughly 20 math keys I recomputed were correct; math wrong answers are usually real slips. Math wording repeats: 48–270 number-blind templates per 840-item skill. Explanations are one line: adequate for math, thin for grammar, sometimes mismatched (`sat-rw-sentence-boundaries-hard-b0426`).

## Not checked
- The app was not run; figures were judged from their data.
- Keys outside the sample.
- Difficulty against real item statistics.
- Share of Math in context: about half by a crude length test (official ≈30%).
- Lesson-path and smart-practice weighting; the score curve.
- Where the framework files absolute value.
