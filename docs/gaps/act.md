# ACT (`act`)

**Specification read:**
- "What's on the ACT Test? Exam Sections & Structure", https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/act-exam-sections-and-structure.html, page dated 30 June 2026.
- "Preparing for the ACT Test", 2025–2026 edition, https://www.act.org/content/dam/act/unsecured/documents/Preparing-for-the-ACT-e.pdf.
- "Design Framework for the ACT Enhancements" (Research Report R2519), February 2026, https://www.act.org/content/dam/act/unsecured/documents/R2519-Design-Framework-for-the-ACT-Enhancements-2026-02.pdf (first 200,000 of 517,000 characters read).
- "Enhanced ACT FAQs" (K-12), https://www.act.org/content/act/en/products-and-services/the-act-educator/the-act-test/enhancements-k12/faqs.html, undated.
- Would not open: the 2026–27 "Preparing for the ACT" (`/secured/` copy blocked to robots). The FAQ says it exists; I used the 2025–26 edition.

## Verdict
The timed-test layout is right and current (50/35, 45/50, 36/40, 40/40, field-test questions included in those counts, Science optional and outside the composite); the enhanced form covers every 2026-27 sitting (national online from April 2025, paper from September 2025, school-day from spring 2026). The content is accurate but far narrower than the counts suggest. English is 6,603 one-sentence grammar items with no passages and almost none of the rhetorical skills that make up about 40% of the section. Science is 1,500 single-table items, not passage sets. Math still uses five options (now four) and its "hard" tier is routine.

## Coverage against the official outline
| Official category | Official weight | App skills | App share of section | Judgement |
|---|---|---|---|---|
| English: Production of Writing | 38–43% | `transitions`, `rhetorical_synthesis` | 8.0% (531) | thin; topic development and organization missing |
| English: Knowledge of Language | 18–23% | `concision`, part of `usage_idioms` | 10.9% as filed; about 3% counted as ACT does | thin |
| English: Conventions | 38–43% | 8 grammar skills, rest of `usage_idioms` | 81.1% | over-weighted |
| Math: Number & Quantity | 10–12% | 4 skills | 14.7% | good |
| Math: Algebra | 17–20% | 7 skills | 25.8% | over-weighted |
| Math: Functions | 17–20% | 5 skills | 18.4% | good |
| Math: Geometry | 17–20% | 7 skills | 15.2% | thin in the core (see G5) |
| Math: Statistics & Probability | 12–15% | 7 skills | 25.8% (includes ratio and proportion skills) | over-weighted |
| Math: Integrating Essential Skills | 20% | ratios, proportions, area/volume, statistics, number properties | about 18% | good |
| Reading: Key Ideas & Details | 44–52% | `main_idea`, `inferences`, `command_of_evidence` | 54.6% (62% in the long sets) | good |
| Reading: Craft & Structure | 26–33% | `words_in_context`, `text_structure_purpose` | 34.1% | good |
| Reading: Integration of Knowledge & Ideas | 19–26% | `cross_text_connections` | 11.2% (6.7% in the long sets) | thin |
| Science: Interpretation of Data | 38–50% | `data_representation`, `trends_extrapolation` | 64.8% | over-weighted |
| Science: Scientific Investigation | 18–32% | `experimental_design` | 32.4% | good |
| Science: Evaluating Arguments & Models | 24–38% | `conflicting_viewpoints` | 2.8% (about 8% with three evidence families in `experimental_design`) | thin |
| Writing (optional essay) | separate 2–12 score | none | 0 | missing |

## Gaps
### G1. English has no passages and almost no Production of Writing
- Severity: High
- Kind: format
- Official: questions sit beside essays (5 scored essays of about 340 or 185 words, plus field-test essays; Design Framework). Production of Writing is 38–43% (act.org sections page).
- App: all 6,603 items are standalone; the longest prompt is 80 words. No add/delete-a-sentence, placement, introduction/conclusion or writer's-goal item exists. A random 50-question section holds about 4 Production of Writing items; the real one has 19–21.
- Suggested work: essays in the three genres with 5 or 10 questions each in the official mix, tagged `passage-set:` so the timed test deals them whole.
- Size: L

### G2. Science items are single tables, not passage sets
- Severity: High (for students who take Science)
- Kind: format
- Official: 6 scored passages plus 1 field-test: 2 Data Representation, 3 Research Summaries, 1 Conflicting Viewpoints (Design Framework).
- App: 1,458 items each on one table or scatter from 40 templated experiments (tables of 2–3 columns; 83 figures, all scatter). No item needs two figures. The timed test deals 40 unrelated stimuli.
- Suggested work: sets built from the existing experiments (procedure, two or three tables or graphs, 5–7 questions, some cross-figure); line graphs with several curves, bar charts.
- Size: L

### G3. Math uses five options
- Severity: Medium
- Kind: out of date
- Official: enhanced Math has four options (Design Framework; the 2025–26 guide says every question has four).
- App: 14,455 of 14,652 Math items have five (`docs/content-authoring.md`: "5 for ACT Math").
- Suggested work: regenerate with four; update the docs.
- Size: S

### G4. Hard Math is not hard
- Severity: Medium
- Kind: level
- Official: late questions combine concepts (my judgement, not a quoted rule).
- App: hard items are one- or two-step, e.g. `act-math-sequences-hard-b0096` (recursive rule for 10, 11, 12, 13), `act-math-proportions-hard-q09`, `act-math-area-volume-hard-b0136`, `act-math-trig-functions-hard-b0160`. Tiers differ mainly in number size.
- Suggested work: multi-step families (geometry with algebra, "which must be true", counting with probability).
- Size: L

### G5. Math balance and missing topics
- Severity: Medium
- Kind: weighting
- Official: about 3 advanced-topic items per form (7%) (Design Framework).
- App: complex numbers, matrices/vectors, logarithms and trig functions are 14.7% (6–7 per test). `circles`, `right_triangles` and `trigonometry` have 24 items each (0.5% together). No function graph or coordinate figure; nothing on domain and range, inverse or piecewise functions, asymptotes, or conics other than circles; 23 items on permutations and combinations.
- Suggested work: grow the three small skills, add the missing families, weight the timed-test draw.
- Size: M

### G6. Science: evaluation of models thin, no background-knowledge items
- Severity: Medium
- Kind: thin topic
- Official: Evaluating Arguments and Models 24–38%; 5–8 items (15–24%) need background knowledge (Design Framework).
- App: 42 conflicting-viewpoints items on 18 topics, at most 5 per topic (a real set has 6–7); a random test holds about one. No item needs outside science knowledge.
- Suggested work: 7 questions per viewpoint set, dealt as a set; a small basic-science pool.
- Size: M

### G7. Reading: few long sets, no visual element, weak third category
- Severity: Medium
- Kind: stimulus
- Official: four passages of about 650–750 words, nine questions each; a form has a paired set or one with a graph, figure or table.
- App: 15 long sets (135 items, good quality), enough for under four tests; 3 are paired, none has a table or figure. The other 480 items are on texts under 200 words. The timed test has no genre rule.
- Suggested work: 10–15 more sets including several with a data element; one literary set per test.
- Size: L

### G8. Second defensible answer in one agreement family
- Severity: Medium
- Kind: accuracy
- App: 26 hard agreement items offer a simple-past option, which agrees with any subject; with "for several years" it is correct English: `act-english-subject-verb-agreement-hard-b0175`, `-b0040`, `-b0036`.
- Suggested work: drop past-tense options from agreement items.
- Size: S

### G9. Lessons do not progress
- Severity: Low
- Kind: other
- App: teaching screens are identical across easy, medium and hard in all 52 skills. Hard statistics asks standard deviation and quartiles, hard probability counting, hard functions composition; none is taught.
- Suggested work: tier-specific screens.
- Size: M

### G10. Writing test absent
- Severity: Low
- Kind: format
- Official: optional 40-minute essay, three perspectives, four domains, 2–12; not in the composite.
- App: nothing. Substitute: prompts, a planning checklist, the four domains as a self-scoring guide.
- Size: S

## Outside the specification, wrong or unsuitable
- `rhetorical_synthesis` (33 items): the SAT's student-notes format, not an ACT type.
- ACT lessons name the SAT: `act-english-transitions-*`, `act-reading-command-of-evidence-*`.
- Lesson `act-english-concision-*`: the example is ungrammatical and its "fix" drops the cause.
- `act-science-experimental-design-hard-b0068`: says "the same car", then that the car was not kept the same.
- `act-math-trig-functions-hard-b0158`: options π and 2π/2 are equal (both wrong).
- Implausible contexts: `act-math-proportions-hard-b0147` (person 9 feet tall), `act-math-trig-functions-medium-b0155` (Ferris wheel, 10-hour cycle).
- Explanation does not match item: `act-english-transitions-easy-b0085`, `act-english-pronouns-medium-b0094`.
- British spelling: "colour" (probability lessons and questions), "neighbour" (science rationales).

## Sample read
Beyond the pack: about 140 questions (46 English, 49 Math, 23 Science, 24 Reading including two full nine-question sets) and 11 lessons. Math keys checked by hand were correct; wrong options model real errors. Reading sets and conflicting-viewpoint passages are well written. Science reasons from data, not recall, but hard items are still one lookup or subtraction. English filler sentences often do not cohere (`act-english-usage-idioms-hard-b0159`); explanations state a general rule only. NO CHANGE is correct in 25% of items; answer positions are balanced.

## Not checked
The 2026–27 guide; the last 60% of the Design Framework; the app running (figures, the timed test as dealt: shares come from bank counts and from reading `timed_test.dart`). Keys were checked only in the sample. Level judgements rest on my knowledge of released forms, not on a form opened for this review.
