# AP Macroeconomics (`apmacro`)

**Specification read:**
- *AP Macroeconomics Course and Exam Description*, V.1, "Effective Fall 2026": https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-and-exam-description.pdf (a few lines of Topic 4.7 were garbled).
- *CED Clarifications and Corrections*: https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-and-exam-description-clarifications.pdf (Topic 2.7 wording, for spring 2027).
- AP Central exam, course and Course Changes pages; AP Students assessment page (exam 7 May 2027; no change announced).
- Would not open: the exam-instructions PDF. Calculator rule (four-function, both sections) is from the CED and AP Students.

## Verdict
The six units, the 60-in-70 layout and the current monetary-policy framework (ample and limited reserves, interest on reserves, the reserve market graph) are present, and I found no wrong answer key. The content is not yet exam-like: 62% of questions are term recognition, no text question asks for a chain of effects, and Unit 5 has half its official weight. The real exam also appears to use five answer options, not four.

## Coverage against the official outline
App share is by content (graph, debt and quantity-theory items moved to their official unit); the app's own unit labels are in brackets.

| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Basic Economic Concepts | 5–10% | `mac_basics` | 9% (9%) | Good; 1.4–1.6 thin |
| 2 Indicators & Business Cycle | 12–17% | `mac_gdp`, `mac_indicators` | 18% (18%) | Slightly over; 2.2, 2.5, 2.7 thin |
| 3 National Income & Price Determination | 17–27% | `mac_adas`, `mac_fiscal`, part of `mac_graphs` | 18% (18%) | Low edge; static AD-AS |
| 4 Financial Sector | 18–23% | `mac_money`, `mac_assets`, `mac_monetary`, most of `mac_graphs` | 29% (36%) | Over-weighted |
| 5 Long-Run Consequences | 20–30% | `mac_longrun`, pieces of three others | 15% (9%) | Under-weighted, thin |
| 6 Open Economy | 10–13% | `mac_trade`, forex graphs | 10% (9%) | Weight good; 6.1, 6.4, 6.6 thin |

## Gaps

### G1. Mostly recall; no chain reasoning outside graphs
- Severity: High
- Kind: skills
- Official: CED exam overview: Principles and Models 30–40%, Interpretation 25–32%, Manipulation 30–40% of multiple choice. Skills 2.B, 3.A, 3.B ask for outcomes across markets.
- App: 494 of 792 (62%) are six term/definition/situation forms over 128 terms; 118 (15%) calculations; 180 (23%) graphs, about 120 with a shift. No text question runs, say, deficit spending to real interest rate to investment to exchange rate to net exports.
- Suggested work: a scenario family for every unit (a policy or shock, then its effects in two or three markets); cut recall to about 35%.
- Size: L

### G2. Unit 5 at half weight, three topics nearly absent
- Severity: High
- Kind: weighting
- Official: Unit 5 is 20–30%; Topics 5.1 (combined fiscal and monetary action), 5.4 (deficits and debt), 5.6 (aggregate production function, per-capita growth), 5.7 (public policy and growth).
- App: 9% as labelled, 15% by content; the timed test draws at random from one pool, so it inherits this. Zero hits for "production function" and "infrastructure"; no combined-policy question.
- Suggested work: split `mac_longrun` into three skills (Phillips curve and money growth; deficits, debt and crowding out; growth) and give the timed test unit quotas.
- Size: M

### G3. Hard tier is not exam-hard
- Severity: Medium
- Kind: level
- Official: skills 2.B, 3.B, 3.C join two markets, or a calculation and an inference.
- App: hard concept questions are medium forms turned round (`apmacro-mac-mac-basics-hard-q01`). Only hard graph and multiplier families reach exam level.
- Suggested work: fill hard from the G1 family and two-step calculations.
- Size: M

### G4. Supply and demand: no graph, no shifts
- Severity: Medium
- Kind: thin topic
- Official: Topics 1.4–1.6; the demand and supply graph is on the required list.
- App: four terms only; zero hits for "equilibrium price", "substitute", "normal good". Microeconomics already has `mg_equilibrium` and `mg_shift`.
- Suggested work: reuse those families in `mac_basics`.
- Size: S

### G5. AD-AS graph never shows a curve moving
- Severity: Medium
- Kind: thin topic
- Official: Topics 3.6, 3.7, 5.6: demand and supply shocks, LRAS shift as growth.
- App: four forms, all on one static crossing; stagflation is a definition only.
- Suggested work: shift forms like the money-market and forex families.
- Size: S

### G6. Required calculations that are missing
- Severity: Medium
- Kind: missing topic
- Official: calculate the current account, CFA and balance of payments (6.1), nominal GDP (2.1), cyclical unemployment (2.3), per-capita growth (5.6). About 16–20% of questions are numerical.
- App: the numeric share is right and the ten existing families (GDP to currency conversion) are sound. None of the four above; no table stimulus anywhere.
- Suggested work: four small families, two with a table.
- Size: M

### G7. Five answer options on the real exam
- Severity: Medium
- Kind: format
- Official: every sample question in the Fall 2026 CED has options A–E; the exam page gives no number.
- App: all 792 have four.
- Suggested work: confirm on a released item; add a fifth option (Microeconomics too) or say so in the test intro.
- Status, 27 December 2026: open. Questions have four choices, the exam's samples five (course description effective Fall 2026, pp. 134 to 138). The
  College Board's list of course changes records no cut to four for this course. The practice test's intro now says so; no question was changed.
- Size: M

### G8. Thin spots elsewhere in the outline
- Severity: Medium
- Kind: thin topic
- Official and App: limits of GDP (2.2: one term); CPI substitution bias (2.4: none); costs of unexpected inflation (2.5: one calculation form); peak, trough, output gap (2.7: none; the business-cycle definition does match the corrected wording); bond prices versus interest rates (4.1: one mention); balance sheets (4.4: none, as the roadmap says); policy and tariffs acting on the exchange rate (6.4) and interest-rate differentials moving capital (6.6): definitions and a few graph options.
- Suggested work: a scenario form for each; a T-account table.
- Size: M

### G9. Monetary policy: current, with small weaknesses
- Severity: Low
- Kind: other
- Official: Topic 4.6 (POL-1.D): tools differ by regime; the United States has ample reserves and uses interest on reserves, an "administered" rate; money market, reserve market and AD-AS models.
- App: nothing out of date. Terms for both regimes, interest on reserves and policy rate; 23 reserve-market graph questions with the flat sections. But "administered" appears nowhere; all 10 medium reserve-market questions are the ample case with the same answer, so the graph is not needed; the seven hard money-market questions omit the limited-reserves condition.
- Suggested work: limited-case draws, the term, chain items from interest on reserves to AD.
- Size: S

### G10. Give-away in hard foreign-exchange graphs
- Severity: Medium
- Kind: accuracy
- Official: project rule 3.
- App: in all five, three options share one ending and only the key has the other: `apmacro-mac-mac-trade-hard-b0008`, `-trade-hard-q05`, `-trade-hard-q10`, `-graphs-hard-q04`, `-graphs-hard-q10`.
- Suggested work: split the endings two and two.
- Size: S

### G11. No free response
- Severity: High (known)
- Kind: format
- Official: three questions, 60 minutes, 33% of the score; graph drawing is tested only here.
- App: none.
- Suggested work: "which correctly labeled graph shows this" questions; multi-part prompts with a self-scoring checklist.
- Size: L

## Outside the specification, wrong or unsuitable
No wrong key, nothing unsuitable and no non-American usage found. Weak items: `apmacro-mac-mac-gdp-hard-b0012` (the key describes consumption instead of showing a case of it); `apmacro-mac-mac-adas-medium-b0008` and `-b0009` (identical options on near-identical graphs). "Present value" (`mac_assets`) did not appear in the CED extract for Topic 4.1 (unconfirmed). The M1 and M2 definitions sit awkwardly together on savings deposits (not checked against the CED).

## Sample read
Beyond the pack: 47 questions (27 graph questions of every type; a medium and a hard concept question from each of ten skills), every distinct graph and calculation prompt form (48 and 43), and seven lessons. Eight graph crossings recomputed; all keys held. Calculation wrong answers are real student slips. `alt` text gives coordinates, never the answer. Answer position and length give nothing away. Concept explanations only restate the definition. Six of seven lessons are glossaries whose worked example is a definition, even where the skill needs formulas (`mac_fiscal`, `mac_indicators`).

## Not checked
- About 650 questions individually; no generator or validator run; no figure seen rendered.
- The option count on a live exam (inferred from CED samples).
- The calculator-policy page; the reserve market graph's exact shape in the CED appendix (the extract gave labels only).
- Released free-response questions.
