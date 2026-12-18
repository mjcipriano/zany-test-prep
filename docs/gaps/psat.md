# PSAT/NMSQT and PSAT 10 (`psat`)

**Specification read:**
- *Assessment Framework for the Digital SAT Suite*, v4.0, September 2026: https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf (Tables 2, 7, 10, 16–20, 27, §4.4.1, App. B). Read as extracted text; the final seventh was not read.
- PSAT/NMSQT structure, Math, and Reading and Writing pages (undated, live Dec 2026): https://satsuite.collegeboard.org/in-school-assessments/whats-on-the-test/psat-nmsqt/structure (and `/math`, `/reading-writing`).
- *PSAT/NMSQT Student Guide*, Fall 2026, and *Understanding Scores for Educators*, Fall 2026: https://satsuite.collegeboard.org/media/pdf/psat-nmsqt-student-guide.pdf, https://satsuite.collegeboard.org/media/pdf/understanding-scores-educators-psat-nmsqt-psat-8-9.pdf
- PSAT 10 dates (next sitting 1 March–30 April 2027) and the PSAT 10 comparison: https://satsuite.collegeboard.org/psat-10/test-dates, https://satsuite.collegeboard.org/help-center/how-psat-nmsqt-different-psat-10-and-psat-8-9
- Conflict: the PSAT/NMSQT Math web page lists circles, margin of error and evaluating statistical claims; framework Table 17 and §4.4.1 exclude them. I followed the framework.

## Verdict
The shell is right (27 questions/32 min ×2, 22/35 ×2, two-stage adaptive, 160–760 per section, 320–1520 total), but the content is the SAT with a different seed, not a PSAT: the same families in every skill, the same 104 passages, 2,002 questions identical to SAT items, nothing removed. The two things that matter most: Reading and Writing is two-thirds grammar where the test is about a quarter, and the hard tier sits near the real test's easy-to-medium, so the app cannot prepare a National Merit candidate. Math coverage is broad and the reading passages are well written.

## Coverage against the official outline
| Official domain | Official weight | App skills | App share | Judgement |
|---|---|---|---|---|
| RW: Information and Ideas | ≈26% (12–14 q) | main_idea, inferences, command_of_evidence, quantitative_evidence | 16.1% (534; 282 are table items) | thin; official forms missing |
| RW: Craft and Structure | ≈28% (13–15) | words_in_context, text_structure_purpose, cross_text_connections | 6.3% (210) | thin |
| RW: Expression of Ideas | ≈20% (8–12) | transitions, rhetorical_synthesis, concision | 10.2% (339) | thin; synthesis 33 only |
| RW: Standard English Conventions | ≈26% (11–15) | eight grammar skills | 67.3% (2,232) | over-weighted |
| Math: Algebra | ≈35% (13–15) | five skills | 23.4% (900) | under-weighted |
| Math: Advanced Math | ≈32.5% (12–14) | six skills | 28.1% (1,080) | good |
| Math: Problem-Solving and Data Analysis | ≈20% (7–9) | eight skills | 37.2% (1,428) | over-weighted |
| Math: Geometry and Trigonometry | ≈12.5% (4–6) | five skills | 11.2% (432) | good share; includes SAT-only circles |

## Gaps
### G1. Reading and Writing is two-thirds grammar, in the pool and in the timed test
- Severity: High
- Kind: weighting
- Official: Table 10, shares above.
- App: `timed_test.dart` picks by difficulty only, so a 54-question section averages about 36 conventions and 3 Craft and Structure questions (official 11–15 and 13–15). The score estimate inherits this.
- Suggested work: domain quotas in the test assembler; grow reading (G3).
- Size: S for quotas

### G2. Hard tier is not hard; tiers barely differ
- Severity: High
- Kind: level
- Official: module 2 on the harder route is mostly hard items; 760 requires them (Table 7, §2.3.1).
- App: hard items include `psat-math-linear-equations-hard-q01` (4x + 7 = 12), `psat-math-functions-hard-b0033` (f(0)), `psat-math-circles-hard-q08` (circumference from diameter), `psat-math-probability-hard-b0018`. Hard and easy linear-equation tiers draw the same families. `psat-rw-punctuation-hard-b0019` matches `-medium-b0005`. All 42 skills have identical lesson screens in all three tiers.
- Suggested work: write real hard families (multi-step, parameters, dense texts); re-tier existing items.
- Size: L

### G3. Reading questions miss the official forms and use few, over-long passages
- Severity: High
- Kind: format
- Official: one question per 25–150-word text; Words in Context is mainly a blank; Inferences complete a text; Cross-Text gives two real texts; literature includes published prose and poetry.
- App: 0 blank-style vocabulary items, 0 "most logically completes", 0 underlined-sentence items, 1 poem mention; 84 passages reused across five skills, 72 of them over 150 words; cross-text "texts" are 35-word summaries of an author's view (20 pairs).
- Suggested work: several hundred new short texts in the official stems.
- Size: L

### G4. Three wrong answer keys
- Severity: High
- Kind: accuracy
- App: `psat-math-nonlinear-equations-hard-b0009`, `-b0014`, `-b0029` (√(x − a) = x − a) are keyed "Exactly one"; both x = a and x = a + 1 work, so "Exactly two" is right. The explanation's claim that a square root cannot equal 0 is false. Five SAT items share the fault (e.g. `sat-math-nonlinear-equations-hard-q17`).
- Suggested work: fix the `ne_radical` generator check.
- Size: S

### G5. SAT-only content left in; nothing tuned for the PSAT
- Severity: Medium
- Kind: other (out of scope)
- Official: circles are SAT-only (§4.4.1); Table 17 has "Inference from sample statistics" without margin of error and omits evaluating statistical claims; radians and unit circle are SAT-only.
- App: `circles` (24 questions, 3 lessons), 65 margin-of-error items and 21 study-design items in `statistical_inference`, 3 radian items; the lessons teach these.
- Suggested work: drop or tag them for `psat`; rebalance toward G6.
- Size: S

### G6. Math weighting
- Severity: Medium
- Kind: weighting
- Official/App: table above; the timed test follows the pool.
- Suggested work: quotas per domain (with G1).
- Size: S

### G7. Too few student-produced responses
- Severity: Medium
- Kind: format
- Official: ≈25% of Math (8–12 of 40), in every domain (Table 20).
- App: it does have numeric entry, contrary to the project lead: 359 items, 9.3% of Math; none in eight skills (polynomials, nonlinear_equations, data_analysis, statistical_inference, angles_polygons, circles, right_triangles, trigonometry); one negative answer, 38 non-integer.
- Suggested work: entry variants in every skill; a 25% quota in tests.
- Size: M

### G8. Graphics
- Severity: Medium
- Kind: stimulus
- Official: Math uses xy-plane graphs, geometric figures and statistical displays; RW uses tables, bar graphs and line graphs beside a text.
- App: 256 figures: 180 scatterplots, 76 basic shapes. No graphed line, parabola or exponential, no bar graph, histogram, dot plot or box plot (the `graphs` subskill is tables), no figure in `angles_polygons`. RW has tables only, with a one-line claim and no text.
- Suggested work: function-graph and chart figure kinds; RW graph items with a short text.
- Size: L

### G9. Grammar and expression topics outside the tested points
- Severity: Medium
- Kind: other (out of scope)
- Official: App. B lists boundaries, agreement, verb forms, modifier placement, plurals and possessives; Expression of Ideas is transitions and rhetorical synthesis only.
- App: `concision` (48), `parallel_structure` (282), pronoun case and reflexives in `pronouns` (282), hyphen and quotation-mark families. Most items are one bare sentence, not a short text.
- Suggested work: shift volume to synthesis and boundaries in context.
- Size: M

### G10. Nothing on what the PSAT is for
- Severity: Medium
- Kind: other
- Official: Selection Index = (2 × RW + Math) ÷ 10, 48–228, PSAT/NMSQT only, normally grade 11; PSAT 10 is the same test and does not qualify; benchmarks 460/510 (grade 11), 430/480 (grade 10).
- App: no mention of National Merit or the index in `lib/`, lessons or `exam.yaml`. What it does state is accurate.
- Suggested work: Selection Index on the results screen; one information card.
- Size: S

## Outside the specification, wrong or unsuitable
- Wrong keys: G4. Arguable: `psat-rw-punctuation-medium-b0005` ("orchestra tuned ___ instruments": "their" is defensible).
- Template faults: `psat-math-two-way-tables-hard-b0001` ("did NOT meet the condition (voted yes)"); `psat-math-scatterplots-hard-b0031` (car values negative); `psat-math-statistical-inference-hard-q12` (streaming customers and library hours; "67.3333%"); `psat-rw-transitions-medium-b0012` (explanation cites a word not in the text); `psat-rw-modifiers-medium-b0015` (absurd wrong answers).
- Answer cues: shortest choice correct in 58% of `concision`, 43% of `transitions`, 42% of `words_in_context`.
- Lessons: the concision example drops the stated reason; the Words in Context lesson describes a blank form the app never asks.
- Nothing unsuitable for teenagers; American English throughout.

## Sample read
Beyond the pack: about 150 questions (all 42 skills, all tiers) and nine lessons. Math is accurate apart from G4, with error-based wrong answers and short, usable explanations. Reading passages are original and varied (about a quarter narrative); wrong answers are believable at hard and weak at easy. Answer positions are balanced.

## Not checked
- Framework text after character 600,000, and whether special right triangles are in PSAT scope (two readings disagreed: unconfirmed).
- Score curves against official tables (none published); the app was not run, so entry screen and timer were not seen.
- Keys beyond the sample.
- Real difficulty data.
