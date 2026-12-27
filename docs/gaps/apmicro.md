# AP Microeconomics (`apmicro`)

**Specification read:**
- *AP Microeconomics Course and Exam Description*, V.1, "Effective Fall 2026" (© 2026): https://apcentral.collegeboard.org/media/pdf/ap-microeconomics-course-and-exam-description.pdf
- CED clarifications and corrections (June 2026; front matter only, no topic changes): https://apcentral.collegeboard.org/media/pdf/ap-microeconomics-course-and-exam-description-clarifications.pdf
- AP Central exam page (exam on May 4, 2027; hybrid digital in Bluebook): https://apcentral.collegeboard.org/courses/ap-microeconomics/exam
- AP Exams Calculator Policy, 2026-27 (four-function only; Desmos four-function built into Bluebook): https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/exam-policies/calculator-policy
- Course changes overview (no change listed for Microeconomics for May 2027): https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview
- Would not open: direct download of the CED PDF (network block). It was read through WebFetch in three parts, so its wording reached me as a tool's paraphrase.

## Verdict
The six units, 60 questions in 70 minutes and the main graphs are right, and I found no wrong answer key in about 300 questions. But the bank is 63% vocabulary matching, where the exam is mostly explaining and predicting outcomes, and it has no data tables, no trade graph and almost no oligopoly. Unit 4 is under-weighted and Unit 6 over-weighted. A student would know the terms and the single-graph readings, and be under-prepared for cause-and-effect and table questions.

## Coverage against the official outline
Shares count `mic_graphs` questions by their subject, not under Unit 2 where the app files them.

| Official unit | Official weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Basic Economic Concepts | 12–15% | `mic_basics` (+6 graphs) | 78 (9.8%) | thin; 1.2, 1.5 missing |
| 2 Supply and Demand | 20–25% | `mic_markets`, `mic_elasticity` (+19) | 163 (20.6%) | good weight; 2.9 filed in Unit 6, no ceilings or trade graph |
| 3 Production, Cost, Perfect Competition | 22–25% | `mic_production`, `mic_costs`, `mic_competition` (+12) | 228 (28.8%) | over-weighted; no tables |
| 4 Imperfect Competition | 15–22% | `mic_imperfect` (+16) | 88 (11.1%) | under-weighted; oligopoly thin |
| 5 Factor Markets | 10–13% | `mic_factors` (+8) | 80 (10.1%) | good; 5.2 thin |
| 6 Market Failure and Government | 8–13% | `mic_failure`, `mic_policy` (+11) | 155 (19.6%) | over-weighted |

## Gaps

### G1. Mostly recall, little explaining or predicting
- Severity: High
- Kind: skills
- Official: multiple choice is Principles and Models 30–42%, Interpretation 37–47%, Manipulation 16–25% (CED exam overview).
- App: 498 of 792 questions come from six define/illustrate/name-the-term templates. Only 52 prompts ask for an outcome or effect, nearly all graph readings.
- Suggested work: a family of "X changes; what happens to price, output, profit, number of firms, surplus" questions in every unit, without numbers.
- Size: L

### G2. Oligopoly and game theory thin; price discrimination vocabulary only
- Severity: High
- Kind: thin topic
- Official: 4.5 (dominant strategy, Nash equilibrium, collusion, cartels, Prisoner's Dilemma); 4.3.
- App: 9 payoff-matrix questions, 4 of them cell look-ups (`imperfect-easy-b0001`); payoffs are random, so none shows an incentive to cheat. "Collusion" appears nowhere, "oligopoly" twice. Price discrimination has 9 questions, none with a graph or numbers.
- Suggested work: dilemma-shaped matrices; questions on collusion, cheating and a payoff change; a perfect price discrimination graph.
- Size: M

### G3. No data tables or multi-step calculations
- Severity: High
- Kind: stimulus
- Official: 20–30% of multiple choice involves numbers (skills 1.C, 2.C, 3.C).
- App: no table except the 9 payoff matrices. `mic_production` (72) is all vocabulary. Nothing computes marginal product or marginal cost from a schedule, elasticity from prices and quantities (all 15 give percentages), total revenue along a demand schedule, or utility maximization with a budget.
- Suggested work: table-based families for 3.1, 3.2, 3.5, 2.3, 1.6 and 5.3.
- Size: M

### G4. Official topics with no questions
- Severity: Medium
- Kind: missing topic
- Official: 1.2 economic systems; 1.5 and 1.6 marginal benefit against marginal cost; 2.1 income and substitution effects; 3.7 constant-, increasing- and decreasing-cost industries; 5.2 shifts of labor demand and supply; 6.1 asymmetric information; 6.2 property rights and private solutions; 6.5 sources of inequality.
- App: zero keyword hits for each in questions and lessons (labor supply: 2). All 21 production possibilities curves are straight lines; none is bowed or shifts.
- Suggested work: add these terms and scenarios; add bowed and shifting curves.
- Size: M

### G5. Standard graphs not drawn
- Severity: Medium
- Kind: stimulus
- Official: provided graphs appear in multiple choice; 2.8, 2.9, 3.7, 4.2, 6.4.
- App draws: supply and demand, floor, tax, competitive firm, long-run average cost, monopoly with deadweight loss, marginal-cost pricing of a natural monopoly, monopolistic competition, monopsony, externalities, Lorenz. Not drawn: firm and market side by side, tariff with world price (`mic_policy` has 0 figures), price ceiling (5 floors, 0 ceilings), competitive-market subsidy, fair-return price, competitive labor market. All 34 monopoly graphs have flat marginal cost. No lettered areas; no "which graph shows" items.
- Suggested work: add these figures.
- Size: L

### G6. Unit weighting
- Severity: Medium
- Kind: weighting
- Official: Unit 4 15–22%, Unit 6 8–13%.
- App: Unit 4 11%, Unit 6 20% (see table).
- Suggested work: split `mic_imperfect` into two skills; merge or trim `mic_failure`/`mic_policy`; move trade to Unit 2.
- Size: S

### G7. Tiers and lessons do not differ
- Severity: Medium
- Kind: level
- Official: harder items chain two or three steps.
- App: 30 questions appear word for word in both medium and hard (`competition-hard-b0003` = `competition-medium-q06`). Hard concept items are still term matching. The three lessons of a skill are identical (four skills checked), so 33 lessons are 11 glossary lists.
- Suggested work: remove duplicates; define hard as multi-step; write graph lessons.
- Size: M

### G8. Free response absent
- Severity: Medium
- Kind: format
- Official: 3 questions, 60 minutes, a third of the score; 30–50% of its points are for drawing graphs.
- App: none.
- Suggested work: "which graph is correctly drawn" items and worked long questions with a self-check list.
- Size: L

### G9. Number of answer options
- Severity: Low
- Kind: format
- Official: the CED's sample questions have five options (A–E); the exam pages do not state a number. Unconfirmed for May 2027.
- App: four options throughout.
- Suggested work: confirm with a current practice exam in AP Classroom.
- Status, 27 December 2026: open. Questions have four choices, the exam's samples five (course description effective Fall 2026, pp. 126 to 132). The
  College Board's list of course changes records no cut to four for this course. The practice test's intro now says so; no question was changed.
- Size: S

### G10. Low variety and weak wrong answers
- Severity: Low
- Kind: other
- App: 639 distinct prompts in 792. Firm graphs reuse two cost sets rescaled. Zero-width ranges ("From 200 to 200 units", `costs-easy-b0003`, `costs-easy-b0006`, `costs-easy-q05`). Tax shares that do not add up ("$2 of each $2 and sellers bear $1", `graphs-medium-b0002`, `graphs-medium-q06`).
- Suggested work: fix the two generators; vary curve sets.
- Size: S

### G11. Timed-test note out of date
- Severity: Low
- Kind: out of date
- Official: four-function calculator allowed on both sections.
- App: the intro says payoff matrices and long-run cost curves are not drawn; both are (9 and 13). It does not mention the calculator.
- Suggested work: correct the text.
- Size: S

## Outside the specification, wrong or unsuitable
No wrong key and nothing unsuitable found. Minor: Lorenz curves give the poorest 20% zero income (`failure-easy-b0012`). Lorenz and Gini get 17 graph questions although the CED excludes drawing them and calculating Gini; reading them is in scope. Compensating differential and economic rent are not named in the CED. Language is American English.

## Sample read
Beyond the pack: about 265 questions. All 74 calculation questions; about 170 of the 220 graph and payoff questions from every family; 22 medium and hard concept questions; 10 lesson files. I reworked about 25 graph items by hand (tax, monopoly, monopsony, externality, Nash) and all keys held. Graph descriptions list coordinates and do not give answers away. Wrong answers in calculations are real slips (inverted ratio, total for average, revenue for profit). Explanations are one line: adequate for arithmetic, a bare definition for concept items.

## Not checked
- How the app picks the 60 timed-test questions, and how figures look on screen.
- About 420 concept questions and 50 graph questions were not read; per-choice rationales were not reviewed.
- The number of answer options on the 2027 exam (G9).
- The CED's exact wording, read only through a summarizing tool.
