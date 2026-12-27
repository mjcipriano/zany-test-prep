# Gap report: every exam against its official specification

Written 18 December 2026, against app version 3.8.0. For future work: nothing in this
report has been fixed yet.

## How this was made

- One independent evaluator per exam (23 in all). Each was given a brief written for
  that exam, a pack of that exam's settings, skill counts and about 50 random questions,
  and no account of how the content was built. Each read the specification in force for
  the next sitting (AP exams in May 2027; SAT, PSAT and ACT sittings in 2026-27) on the
  owner's own pages, read 100 to 330 more questions and several lessons, and wrote a
  report in one fixed outline. The brief is in `docs/gaps/_evaluator-brief.md`.
- The 23 reports are in `docs/gaps/<exam id>.md`, unedited. Each lists the pages it
  read, a coverage table against the official outline, up to twelve gaps with severity,
  evidence, suggested work and size, the wrong or doubtful items it found (with question
  ids), what it read, and what it did not check.
- This page draws the reports together. Claims marked **checked** were re-tested here
  against the content, the code or the official page after the evaluators reported.
  Everything else rests on one evaluator's reading.
- Severity, as given to the evaluators. **High**: a student who relied on the app would
  meet a substantial scored part of the exam unprepared, or would be taught something
  wrong. **Medium**: a real difference from the exam that costs some marks or realism.
  **Low**: polish. Sizes: S a day or less, M several days, L a week or more.

Two statements in the briefs were wrong, and the evaluators corrected them: the app does
have typed-answer questions (SAT, PSAT and PSAT 8/9 Math), and ACT Math has five options,
not four.

## The short answer

1. **The shells are right.** Every timed test has the current question counts and
   timing, including the changes that take effect in 2026-27 (Calculus 29 + 13,
   Precalculus 29 + 13, Statistics 42 on the five-unit framework, Physics 1, Psychology,
   the enhanced ACT). No exam follows a superseded outline.
2. **What is in the app is mostly accurate.** Evaluators re-computed several thousand
   keys. They found a small number of wrong ones, listed in the next section; these come
   first.
3. **Most exams are narrower than their question counts suggest**, in the same few ways:
   the practice test ignores the official weights; "hard" is not hard and lessons do not
   change by tier; the concept-based AP courses are vocabulary trainers; the AP exams
   that are built on sources, data and figures have few or none; and the SAT-suite and
   ACT language sections are mostly one-sentence grammar.
4. **Three things are out of date**: ACT Math has five options (the test now has four);
   AP U.S. Government lacks the four foundational documents required from 2026-27; AP
   Statistics still has 35 questions on content the revision removed.
5. The PSAT and PSAT 8/9 are the SAT bank cut down, not tests pitched at their own
   level and scope.

## Errors found (fix these before adding content)

All **checked** here unless marked otherwise.

**Status, version 3.8.1:** E1 to E7, E9 and E10 are fixed, each with a test
(`tools/tests/test_report_fixes.py`, `test/unit/answer_checker_test.dart`); a recount
over the regenerated content finds none left. From E8, the Human Geography fertility
row and the two Biology signaling rows are rewritten; the rest of E8 is open. From
"Out of date": ACT Math now has four options, AP U.S. Government has the four added
documents (and the Declaration of Independence and free enterprise as concepts), and
the removed AP Statistics families are replaced by two inside the revised Topics 2.8
and 2.9.

**Status, version 3.9.0:** gap A is closed in the app: every practice test is dealt by
the official weights of its content domains or units (`shares` on a module in
`exam.yaml`; `UNIT_WEIGHTS` in `tools/content_gen/ap_exams.py` for the AP courses),
whatever the size of each part of the bank. ACT Reading and the two AP English courses
are still dealt by passage set. A weight cannot make a thin part of the bank varied:
SAT Craft and Structure, ACT Production of Writing and ACT evaluation of models now
come up in their true proportion and will repeat sooner, so C, E and F matter more, not
less. AP Statistics has chi-square tests for two-way tables (its G1). Circles, right
triangles and trigonometry have a practice bank on the SAT, PSAT and ACT (SAT G4, in
part: the families are the existing ones; unit-circle and more circle-equation forms
are still to write).

**Status, version 3.10.0:** a first set of single-question short texts in the SAT
suite's current forms (SAT G2 and G3, in part): 84 hand-written items in
`tools/content_gen/short_texts.py` (24 blanks for the most precise word, 15 logical
completions, 12 findings that support or weaken a claim, 9 on main idea, purpose and
structure, and 12 sets of notes asked for two goals each), on the SAT and PSAT, 56 of
them on the PSAT 8/9. The report asks for 600 or more; this is the mechanism and the
first seventh. Version 3.10.1 adds 15 poems (public domain, the texts already held and
credited for AP Literature, each asked for its main idea, purpose or structure). No
drama or prose fiction yet, and no bar or line graphs. Version 3.11.0 adds a second
batch of 87 (`short_texts2.py`): 18 blanks, 12 completions, 12 findings, 12 on main idea,
purpose, structure and the function of a sentence (five of them short scenes of original
fiction), 9 sets of notes asked for two goals each, and 15 pairs of short texts asked in
the test's form ("how would ... in Text 2 respond to ... in Text 1"), the first
cross-text questions of that kind. That makes 186 on the SAT and PSAT and 123 on the
PSAT 8/9. SAT-suite lessons for four skills gain a screen that names these forms. Still
open: about 400 more to reach the report's figure, drama, excerpts of published prose,
and bar or line graphs in Reading and Writing. Version 3.11.1 fixes ACT G8 (a simple
past that was also correct with "for several years": 19 questions on four exams).
Version 3.12.0 begins ACT G1: four original essays with ten questions each in the
official mix (`act_essays.py`), with the Production of Writing forms the bank lacked
(add or delete a sentence, where a sentence belongs, the best conclusion, specific
evidence, the writer's goal), and the English practice section now opens with two of
them. Version 3.13.0 adds six more essays (ten in all, 100 questions) and makes the
English practice section five essays of ten questions, as on the test; passage sets
the student has not met are now dealt first in every exam's practice test.
Version 3.14.0 begins ACT G2: six Science passage sets of six questions
(`act_science_sets.py`; two Data Representation, three Research Summaries, one
Conflicting Viewpoints), each an introduction with two or three tables, shown by a new
`set` stimulus; the Science practice section opens with two of them. Still open under
G2: more sets (a real section is six passages), graphs with several curves, bar charts.
Version 3.15.0 closes the rest of E8 that could be re-tested: the reported-speech and
time-cue tense families (two right answers), two concession rows, the three history and
writing items named, the Human Geography and Biology overlaps, and the Psychology rows.
It also records the first check of facts against sources (`docs/fact-checks.md`) and
makes two changes to the question screen: the portion a question asks about is
highlighted in an essay, and the tables of a Science set are more compact.
Version 3.16.0 adds six more Science sets with line graphs of two or three curves and bar
charts (twelve sets, 72 questions), and the Science practice section is six passages in the
official mix (G2 closed but for size).
Version 3.17.0 takes up the science and social-science half of C: 900 questions on graphs,
tables and diagrams for Biology, Chemistry, Psychology, Government and Human Geography
(`ap_data*.py`), and practice tests that set aside a share for them (27 of 60, 20 of 60,
24 of 75, 18 of 55 and 18 of 60). They are single questions, not sets of four or five on
one experiment. Environmental Science and the histories are unchanged.
Version 3.18.0 begins D: 524 questions for Physics 1 (functional dependence, answers in
symbols, claims with reasons), Microeconomics and Macroeconomics (chains of cause and
effect, schedules, a price basket, a GDP table, a bank's balance sheet) and Computer
Science Principles (programs to complete, test and compare), and practice tests that set
aside a share for them (14 of 42, 18 of 60, 18 of 60 and 12 of 70). Statistics,
Precalculus and the wording-only parts of D are unchanged.
A practice-test share may now name a skill, and the three Reading and Writing
domains that the bank fills unevenly are divided among their official skills, so
Information and Ideas is no longer six parts in seven graph questions. Everything else
in this report is still open.

| # | What | Where | How many | Cause |
|---|---|---|---|---|
| E1 | Radical equations √(x − a) = x − a keyed as having one solution; x = a also works. The explanation says a square root cannot equal 0 | `ne_radical` in `gaps_gen.py` (medium and hard), SAT, PSAT, PSAT 8/9, ACT | 41 questions (ACT 20, SAT 13, PSAT 4, PSAT 8/9 4) | The valid root is drawn one above c in a quarter of draws, which makes the "extraneous" root valid |
| E2 | Tables keyed "Linear" that are not linear | `rc_function_type` in `precalc_gen.py`, AP Precalculus | 7 questions | Slope and intercept are redrawn for every x |
| E3 | Two options with the same value, one keyed ("6e¹" and "6e"; √(1 + e²ˣ) and √(1 + (eˣ)²)); two identical wrong options | AP Calculus AB and BC | 18 with "e¹" (AB 10, BC 8), 1 arc length, 1 partial fractions | Options compared as text, not by value |
| E4 | A confidence interval printed "0 to 0.2" and keyed "entirely above zero" | `apstats-stat-stat-two-proportions-hard-q10` | 1; the family needs a redraw rule | An interval end rounds to 0 |
| E5 | "For which store does year 1 exceed year 2 by the greatest amount?" when no store's year 1 is larger | SAT 2, PSAT 8/9 1 (for example `psat89-math-data-analysis-hard-b0018`) | 3 | No check that a positive difference exists |
| E6 | Every "Situation 1 / Situation 2" question can be answered without reading it: the key is the option whose two parts recur most among the options | `concept_gen` two-situation form, 11 AP exams | 673 of 673 | Wrong options each change one part of the key |
| E7 | Typed answers: a rounded decimal such as 0.2778 is marked wrong for 5/18 | `lib/domain/services/answer_checker.dart` with `tolerance: 0.0`; 156 SAT items by the evaluator's count | App code, not content | The real test accepts rounded or truncated decimals |
| E8 | Keys that are wrong or have a second defensible answer, one reader's judgement, not re-tested here except the first two | `aphug-hug-hug-population-hard-q08` (checked); AP Biology signaling rows (phosphatase keyed "phosphorylation cascade", receptor keyed "ligand": checked); `aphug-…-agriculture-medium-q04`, `-q07`; ACT agreement items with a simple-past option (26); SAT `vt_reported` (180, half arguable); `aplang-lang-lang-revision-hard-q06`; `apworld-wh-wh-revolutions-hard-q05`; `apeuro-eu-eu-wwii-hard-q05` (wording); AP Psychology and AP Biology items listed in their reports | About 250 | See each report's "Outside the specification, wrong or unsuitable" |
| E9 | The 1861 map's description lists "Territories" under "Free states" | AP U.S. History, 9 map questions (checked) | 9 | Alt text groups unshaded areas under one key label |
| E10 | British spelling in text the app wrote ("labelled", "colour", "centre", "organised") | Most exams; "organised" is in 19 `exam.yaml` descriptions | About 1,100 questions by a word search, some of them quotations from British authors | Formatter and authored text |

Template faults reported once each (garbled wording, impossible contexts such as negative
heart rates or a 9-foot person, options above 1 for a probability, "1 liters") are listed
with ids in the SAT, PSAT, PSAT 8/9, ACT, Statistics, Calculus AB and Physics 1 reports.

## Gaps that run across exams

### A. The practice test ignores the official weights (app code; small; large effect)

`TestAssembler` in `lib/domain/services/timed_test.dart` fills a module from one pool by
difficulty. Shares therefore follow the bank, not the exam (**checked** in the code and
in the counts):

- SAT Reading and Writing: 82% of the bank is Standard English Conventions, so a
  54-question section holds about 44 grammar questions where the real one has 11 to 15.
  PSAT 67%, PSAT 8/9 70%. ACT English: 81% conventions, 8% Production of Writing where
  the test has 38 to 43%.
- AP courses give every skill the same number of questions, so units are flat where the
  exam is not: Calculus BC series 7.7% against 15 to 20%; Biology Units 7 and 8 at 8.3%
  each against 13 to 20% and 10 to 15%; Physics 1 Unit 3 at 11.8% against 18 to 23%;
  Macroeconomics Unit 5 at about half weight; Microeconomics Unit 4 low and Unit 6 high;
  Human Geography Units 5 and 6 low; CSP Big Idea 3 at 52% against 30 to 35%.

A quota mechanism already exists (`quotas:` and `sets:` in `exam.yaml`, used by CSP, AP
Lang and AP Lit). Work: per-domain or per-unit quotas for every exam, and for the
SAT-suite adaptive modules. Quotas only help where the thin skills have enough questions,
so this goes with C, E and F below.

### B. "Hard" is not hard, and lessons are the same at every tier

Reported for ACT Math, SAT, PSAT, PSAT 8/9, Biology, Chemistry, Calculus BC, Precalculus,
Statistics, Physics 1, both economics courses, the three histories, Human Geography,
Psychology, Government and CSP. Typical evidence: hard items that are one substitution
(4x + 7 = 12; f(0); P = τω; log₂16 − log₂2), tiers that draw the same families, and one
teaching card repeated for easy, medium and hard in every skill. Work: decide difficulty
by steps and structure; write multi-step and reasoning families for the hard tier; give
each tier its own teaching screen (the hard tier's topics are often not taught at all).

### C. Sources, data, figures and question sets

The exam form the app lacks most:

- **Histories** (U.S., European, World): every real multiple-choice question sits in a
  set of three or four on a source. The app has a source on 8%, 6% and 4% of questions,
  no primary source, image, cartoon or chart, and 37 to 41% of each bank is date
  ordering, which the exam does not ask. Sourcing, evidence and comparison skills are
  unpracticed. Public-domain primary sources, drawn charts and maps on present-day
  coastlines are all open to the project.
- **Biology, Chemistry, Psychology, Government** (as evaluated; see 3.17.0 above): no figure at all. Estimated share of
  the real section that needs one or a data table: Biology half or more; Chemistry
  practices 1 and 4 are 31 to 42%; Psychology research and data 35%; Government about
  45%. Chemistry needs particulate diagrams, titration curves, energy profiles and
  spectra; Biology graphs with error bars, tables, cladograms and pedigrees; Government
  and Psychology bar and line charts and tables.
- **Human Geography**: 5% of questions have a stimulus (maps, Units 1 and 4 only)
  against 30 to 40%; no population pyramids, model diagrams, tables or sets.
- **Environmental Science**: no text sources and no sets. **Statistics**: few
  one-variable graphs, no sets. **Physics 1**: no graphs or diagrams as answer options.
- **ACT**: English has no passages (6,603 standalone sentences); Science has single
  tables where the test has six passage sets; Reading has 15 long sets, none with a
  graphic. **SAT suite**: 462 reading questions on 84 passages, no blank-style
  vocabulary or text-completion stems, no verse or drama; only scatterplots and simple
  shapes in Math; no bar or line graphs in Reading and Writing.
- **AP Lang**: nine passages and six drafts, each a third or less of real length, in one
  voice. **AP Lit**: no text after 1930, where the exam leans to the twentieth century
  and after (a public-domain limit; needs a decision on original or licensed texts).

### D. Recall where the exam wants reasoning

- The concept-based AP courses are built from a table of terms, each with a definition
  and two one-sentence situations: Biology 129 rows behind 864 questions, Psychology 148
  terms behind 936 (about a quarter of the official vocabulary), Government 125,
  Human Geography 132, CSP 136, and 62 to 67% term matching in Environmental Science and
  both economics courses.
- Physics 1 is 87% numeric substitution where the exam gives calculation 20 to 25% and
  the rest to symbolic derivation, comparison, functional dependence and justified
  claims. Statistics is 60% calculation against 25 to 35%. Precalculus has 9% describe,
  interpret or justify against 30 to 40% for communication and reasoning.
- CSP code questions only ask for the output; none asks to choose, complete, fix or
  compare code.
- Economics has no text-only "what happens next" chains, tables or multi-step
  calculations.

### E. Topics with no questions

Each report lists them with official topic codes after searching the content. The
largest: AP Chemistry (PV = nRT, mass spectra, Maxwell-Boltzmann, weak-base pH and nine
more); Biology (phylogeny, speciation, biogeochemical cycles, meiosis, chi-square,
standard error); Calculus BC (integral and comparison tests, Taylor polynomials away from
0, calculus on power series, parametric second derivatives, polar derivatives); Calculus
AB (tan and sec derivatives, volumes about other lines); Precalculus (most of 3.1, 3.5,
3.6, 3.10 to 3.13, 1.11, 1.13, 1.14); Statistics (chi-square tests, Topics 1.1 to 1.4);
Physics 1 (banked curves, orbital energy, 2D collisions, parallel axis); Environmental
Science (nine of the ten required laws and treaties, pathogens, waste and sewage
treatment); Government (large parts of every unit; required cases only as one-line
holdings); Psychology (six topics with nothing; sensation, sleep, perception nearly
empty); Human Geography, the histories and both economics courses (see reports); SAT
(circles, right triangles and trigonometry: 72 questions of 17,700; rhetorical synthesis
33).

### F. PSAT and PSAT 8/9 are not their own tests

Same families and passages as the SAT (2,002 PSAT questions identical to SAT ones).
PSAT 8/9 carries about 246 questions on topics its framework excludes (rational and
radical equations, trigonometry, circle theorems, margin of error) while Algebra has
half its official weight. Neither says anything about what the test is for; the PSAT has
no National Merit Selection Index.

### G. Out of date

- ACT Math: 14,455 of 14,652 questions have five options; the enhanced ACT has four
  (**checked** on act.org and in the content). Size S.
- AP U.S. Government: the four documents added for 2026-27 (Emancipation Proclamation,
  Federalist No. 39, Gettysburg Address, core principles from *The Wealth of Nations*)
  are absent (**checked** against College Board's clarifications document).
- AP Statistics: 35 questions on combining random variables, removed in the revision.
- Unconfirmed: the AP Macroeconomics and Microeconomics descriptions show sample
  questions with five options; the app has four. The exam pages do not say. Needs one
  look at a current practice exam.

### H. Parts of the exam the app cannot yet train

- **Free response**, share of the score: histories 60%; AP Lang and Lit 55%; Biology,
  Chemistry, Physics 1, Statistics, both Calculus courses, Government, Human Geography
  50%; Environmental Science 40%; Precalculus 37.5%; economics and Psychology 33%;
  CSP 30% (Create task and written response).
  Counted once per exam, as the evaluators were told. Substitutes they suggest: stepped
  multiple-choice sets on one stem with a self-scored rubric; choosing a thesis, evidence
  or next line of a derivation.
- **Calculator-active sections**: Calculus AB and BC Part B and Precalculus Part B draw
  from the same pool as Part A; nothing needs technology.
- **Typed answers** (SAT suite): about 9% of Math against 25%, none in eight skills.
- **Reference material**: no formula sheet, periodic table or pseudocode sheet screen.
- **Optional ACT Writing**: nothing.

## Exam by exam

H, M, L are the numbers of High, Medium and Low gaps in the exam's report.

| Exam | Specification read | H / M / L | What matters most |
|---|---|---|---|
| ACT | act.org sections page (June 2026), Design Framework for the enhancements (Feb 2026) | 2 / 6 / 2 | English has no passages and 8% Production of Writing; Science is single tables, not passage sets; Math has five options and a routine hard tier |
| SAT | Assessment Framework v4.0 (Sept 2026) | 4 / 6 / 1 | Practice test is four-fifths grammar; reading questions few and in older forms; synthesis 33 questions; circles and trigonometry nearly absent |
| PSAT/NMSQT | same framework | 4 / 6 / 0 | Two-thirds grammar; hard tier near real easy-to-medium; it is the SAT bank; wrong keys E1 |
| PSAT 8/9 | same framework | 3 / 6 / 2 | 70% grammar; reading forms missing; about 246 Math questions outside the test's scope |
| AP Biology | CED Fall 2025 | 6 / 6 / 0 | A vocabulary trainer: no data, figures or sets; four of six practices untouched; Units 7 and 8 thin |
| AP Calculus AB | CED with the 2026-27 exam numbers, and clarifications | 2 / 7 / 2 | Accurate (978 keys re-worked); no calculator-active practice; Unit 1 high and Unit 5 low; some topics missing |
| AP Calculus BC | same | 5 / 4 / 2 | Series and Unit 9 at half weight; named convergence tests, Taylor work and polar derivatives missing |
| AP Chemistry | CED Fall 2024 | 4 / 6 / 2 | No drawn representation; a dozen topics with no question; hard tier far below the exam |
| AP Computer Science Principles | CED Fall 2023 (the redesign starts in 2027-28) | 3 / 6 / 2 | Accurate pseudocode (300 keys re-derived); only "what is the output"; concept questions are vocabulary; Big Idea 3 is half the bank |
| AP Environmental Science | CED Fall 2026 | 4 / 5 / 1 | Two-thirds term matching; solutions, experiments and text sources untrained; required legislation absent |
| AP European History | CED Fall 2026 | 4 / 6 / 0 | 6% of questions have a source, none primary; 37% date ordering; culture and the arts absent |
| AP U.S. Government | CED Fall 2026 and clarifications | 5 / 4 / 1 | No stimulus; four newly required documents absent; cases recognized, never applied |
| AP Human Geography | CED Fall 2020 (current) | 3 / 6 / 0 | 5% stimulus against 30 to 40%; one skill of five practiced; topics missing in every unit |
| AP English Language | CED Fall 2024 | 3 / 4 / 1 | Passages a third of real length; nine passages, one voice; 55% of the bank is term labelling the exam does not ask |
| AP English Literature | CED Fall 2024 | 2 / 5 / 2 | Reading questions sound (no key overturned in about 240); nothing after 1930; 36% of the bank drills terms without a text |
| AP Macroeconomics | CED Fall 2026 | 3 / 7 / 1 | Monetary policy is current (ample reserves present); 62% recall; Unit 5 at half weight |
| AP Microeconomics | CED Fall 2026 | 3 / 5 / 3 | 63% vocabulary; oligopoly and game theory thin; no data tables |
| AP Physics 1 | CED Fall 2024 and Fall 2026 clarifications | 2 / 6 / 3 | Frame right, keys right; 87% numeric substitution against 20 to 25% on the exam |
| AP Precalculus | CED Fall 2026 | 5 / 4 / 2 | Weights right, Unit 4 rightly omitted; wrong keys E2; no calculator work; little reasoning; Unit 3 topics missing |
| AP Psychology | CED Fall 2024/2025 | 5 / 3 / 1 | Current five-unit framework; 148 terms; no research-design or data questions (35% of the section) |
| AP Statistics | Revised framework for 2026-27 | 3 / 8 / 0 | Already on the five-unit framework; no chi-square tests; 60% calculation; removed content remains |
| AP U.S. History | CED Fall 2026 | 4 / 4 / 0 | Accurate and balanced; 8% of questions have a source; 37.5% date ordering; social and cultural topics of Periods 6 to 9 missing |
| AP World History | CED Fall 2026 | 3 / 6 / 1 | 96% of questions have no source; 41% date ordering; Europe about a third of developments |

What the evaluators found good, so it is not undone: the SAT-suite and ACT reading
passages (original, varied, sound keys); ACT long reading sets and conflicting-viewpoint
passages; math keys nearly everywhere; AP Lit reading questions; the pseudocode in CSP;
graph questions in calculus, statistics and economics; the best-fit-line and
linearization questions in Physics 1; balance and tone in the histories and Government
(no slant found); nothing unsuitable for teenagers in any exam, including PSAT 8/9.

## A suggested order of work

This is one reading of the reports, for the owner to change.

**Done by v3.19.0 (22 December 2026):** 1; 2; 3; most of 4 (591 short texts, with tables,
bar charts and line graphs; ACT English essays and Science sets; the scope and level of the
PSATs are still the SAT's); most of 5 (source sets for the histories; data questions for the
other courses, which still stand alone); part of 6 (reasoning families for four courses and
1,184 questions of several steps; no lessons for a tier); 8 except the calculator-tagged
pools and reference screens. Open: 7, and the parts named here.

**Done in v3.20.0 (27 December 2026):** the scope and level of the PSATs, and no question shared
between them and the SAT (F); pictures and maps as history sources, 54 sets a course, and practice
tests made of sets (C, histories); hard-tier lessons for every AP course (B, for AP); a quarter of
SAT-suite math typed, and reference sheets (H, in part); exam-length passages in AP English Language
and more modern texts in AP Literature; the formats and scopes read again on the official pages.
Open: hard-tier lessons for the SAT, PSAT and ACT; several data questions on one study;
calculator-tagged pools; five choices for Human Geography and economics; 7 (the list in
`docs/roadmap.md`).

1. **Errors E1 to E7 and E9** (S each): generator fixes with a test that recomputes the
   answer, regenerate, release. E6 changes 673 questions' options.
2. **Out of date** (S to M): ACT Math to four options; the four Government documents;
   remove or replace the 35 Statistics questions.
3. **Quotas in the practice tests** (S in code, per exam in `exam.yaml`), with a note on
   the score estimate where the bank is recall only.
4. **SAT-suite reading and writing** (L): several hundred short texts with current
   stems, synthesis notes, bar and line graphs; then scope and level for PSAT and
   PSAT 8/9 (M). **ACT English passages and Science sets** (L each).
5. **Sets on a source or on data for the AP exams** (L each, shared machinery): history
   source sets from public-domain texts and drawn charts; experiment-and-data sets for
   Biology, Chemistry, Environmental Science and Psychology; charts and tables for
   Government and Human Geography.
6. **Reasoning families and a real hard tier** (L): Physics 1, Statistics, Precalculus,
   economics, CSP code; tier-specific lessons.
7. **Missing topics**, exam by exam from the reports (M each).
8. **Free-response substitutes and calculator-tagged pools** (L), and reference screens
   (S).

## Not checked

- The evaluators did not run the app or look at rendered figures; figures were judged
  from their data and descriptions.
- Each read 150 to 400 of its exam's questions closely; counts over the whole bank come
  from scripts and word searches, and some "zero hits" may miss a topic asked in other
  words.
- Several long specifications were read through a tool that summarizes them in slices,
  so page-level wording is not guaranteed; each report says which parts did not open
  (for example the 2026-27 edition of ACT's preparation guide, parts of the SAT
  framework's appendix, some AP unit guides). Items the evaluators could not confirm on
  an official page are marked "unconfirmed" in their reports.
- Share-of-section estimates for figures and data (Biology, Chemistry, Government) rest
  on the descriptions' sample questions and practice weights, not on a released exam.
- Difficulty was judged against the evaluators' knowledge of the exams, not against
  item statistics.
- Re-testing here covered the errors table (as marked), the bank shares in A, the ACT
  option count, the Precalculus and Calculus timings, and the Government documents.
  The other findings were not re-tested.
- No evaluator compared app text with real exam questions for copying; none reported
  copied text.
