# AP Environmental Science (`apes`)

**Specification read:**
- AP Environmental Science Course and Exam Description, V.1, effective Fall 2026: https://apcentral.collegeboard.org/media/pdf/ap-environmental-science-course-and-exam-description.pdf
- CED clarifications "to be implemented for Fall 2026": https://apcentral.collegeboard.org/media/pdf/ap-environmental-science-course-and-exam-description-clarifications-effective-fall-2026.pdf
- AP Central exam page and course page (2026-27; exam 13 May 2027, fully digital in Bluebook): https://apcentral.collegeboard.org/courses/ap-environmental-science/exam and `/course`
- Course at a Glance (topic list): https://apcentral.collegeboard.org/media/pdf/ap-environmental-science-course-at-a-glance.pdf
- Not opened: CED topic pages 6.1–6.7 (titles confirmed; detail marked "unconfirmed").

For May 2027 nothing structural changes: wording clarifications only. Units, weights and format are as the app assumes.

## Verdict
The app is an accurate vocabulary and basic-calculation trainer on the right nine units, with good original diagrams and data tables. It does not yet train the exam's skills: two thirds of the questions match a term to a definition or scenario, and nothing covers evaluating solutions, experimental design or text sources. The required legislation is almost wholly absent, and many official topics have no question.

## Coverage against the official outline

| Official unit | Weight | App skills | App share (in brackets: with `env_data` reassigned) | Judgement |
|---|---|---|---|---|
| 1 Ecosystems | 6–8% | `env_ecosystems`, `env_cycles` | 16.7% | over-weighted |
| 2 Biodiversity | 6–8% | `env_biodiversity` | 8.3% | good; 2.5, 2.6 missing |
| 3 Populations | 10–15% | `env_populations` | 8.3% (11.5%) | good, slightly light |
| 4 Earth Systems | 10–15% | `env_earth` | 8.3% | thin: 4.5, 4.7 missing |
| 5 Land and Water Use | 10–15% | `env_agriculture`, `env_land` | 16.7% | good on terms; 5.13–5.17 thin |
| 6 Energy | 10–15% | `env_energy` | 8.3% (9.3%) | thin |
| 7 Atmospheric Pollution | 7–10% | `env_air` | 8.3% | good |
| 8 Aquatic and Terrestrial Pollution | 7–10% | `env_pollution` | 8.3% (11.3%) | thin: 5 of 15 topics missing |
| 9 Global Change | 15–20% | `env_global` (+ `env_data`) | 16.7% nominal, 9.6% real | under-weighted; 9.9, 9.10 thin |

## Gaps

### G1. Mostly term matching; three practices untrained
- Severity: High
- Kind: skills
- Official: multiple-choice weights by practice: Concept Explanation 30–38%, Visual 12–19%, Text 6–8%, Experiments 2–4%, Data 12–19%, Math 6–9%, Environmental Solutions 17–23% (CED, Exam Information).
- App: 578 of 864 (67%) come from six templates that name a term, pick its definition or match a scenario. Diagrams 82 (9.5%), data tables and graphs 140 (16%), stand-alone calculations 64 (7%). No question weighs a solution's advantages or drawbacks; none mentions a hypothesis, variable or control (searched).
- Suggested work: families that ask why and what follows; solution questions (response, trade-off, evidence) across Units 5–9; experiment questions (hypothesis, variable, control).
- Size: L

### G2. Required environmental legislation absent
- Severity: High
- Kind: missing topic
- Official: ten required items (CED p. 26): Clean Air Act, Clean Water Act, CITES, CERCLA, Montreal Protocol, Kyoto Protocol, Endangered Species Act, Safe Drinking Water Act, Delaney Clause, RCRA.
- App: nine are never named. Montreal Protocol appears in 6 `env_global` questions, as scenery for CFCs and HFCs.
- Suggested work: a legislation table feeding questions in Units 7–9, plus a lesson screen.
- Size: S

### G3. Official topics with no questions
- Severity: High
- Kind: missing topic
- Official / App (CED topic pages; all searched, zero hits unless stated):
  - 8.15 pathogens (malaria, cholera, tuberculosis and the rest); 8.14 dysentery, mesothelioma.
  - 8.9–8.11: incineration, e-waste, recycling; primary and tertiary treatment (only "secondary treatment", keyed once).
  - 8.2: oil spills, oxygen sag curve, sediment, plastics.
  - 4.7 insolation and seasons; 4.5 global wind patterns (Coriolis term only); 4.3 texture triangle.
  - 5.6 pesticide types; 5.13 urban runoff methods; 5.15 contour plowing, terracing, no-till, windbreaks; 5.17 reforestation.
  - 3.5 Malthusian theory; 3.7 fertility factors; 2.5 natural disruptions; 2.6 adaptation; 1.2 shrubland; 1.3 most aquatic biomes.
  - 9.10 HIPPCO, corridors; 9.9 protection strategies; 9.5 ice cores.
  - 6.9 tidal energy; 6.13 conservation methods; 6.8 active solar. 6.2–6.4 consumption, fuel types, distribution and 6.6 named accidents: no hits; official detail unconfirmed.
- Suggested work: about 60 more concept rows; Unit 8 and Unit 6 first.
- Size: L

### G4. No text-based sources
- Severity: Medium
- Kind: stimulus
- Official: two sets on text sources, mainly Practice 3 (claim, perspective, reasoning and evidence), 6–8% of the section.
- App: 0 passages, though `exam.yaml` lists `passage_reading`.
- Suggested work: 20–30 original short passages, each with 3–4 questions.
- Size: M

### G5. No question sets
- Severity: Medium
- Kind: format
- Official: 80 questions mix stand-alone items with 3–5 quantitative sets, 3–5 qualitative sets and 2 text sets (set size not stated).
- App: every question stands alone; the timed test is one random draw of 80. Stimuli that could carry sets exist (87 tables, 135 figures).
- Suggested work: emit 3–4 questions per stimulus as a set; build the timed test from sets plus singles.
- Size: M

### G6. Free response not trained
- Severity: High
- Kind: format
- Official: Section II, three questions, 40% of the score.
- App: none (stated in the app).
- Suggested work: multiple-choice chains through one scenario (identify, calculate, propose, justify); model answers in lessons.
- Size: L

### G7. Unit weighting and timed test
- Severity: Medium
- Kind: weighting
- Official: unit weights as in the table.
- App: 72 per skill, so Unit 1 gets twice its weight and Units 4, 6 and 9 fall below range; the timed test inherits this. Its intro wrongly says diagrams "are not drawn here".
- Suggested work: per-unit quotas in the timed test; move `env_data` questions to their units; fix the intro.
- Size: S

### G8. Visuals missing: maps and several standard graphs
- Severity: Medium
- Kind: stimulus
- Official: qualitative sets use models and maps; 4.1 plate maps; 8.13 dose-response curves; 3.6 age structure diagrams.
- App: no maps; dose data and age structure only as tables; no texture triangle or oxygen sag curve. Units 2, 5 and 6 have no figure.
- Suggested work: age pyramids, dose-response curve, plate-boundary and wind maps, texture triangle, energy-mix charts.
- Size: M

### G9. "Hard" is not exam-hard, and one template gives its answer away
- Severity: Medium
- Kind: level
- Official: skills such as 1.C, 5.E and 7.C ask for explanation in applied contexts.
- App: hard concept questions only separate similar terms. In all 64 "Situation 1 / Situation 2" questions the key is the option built from the most frequent name in each position (for example `apes-env-env-biodiversity-hard-q07`), so it can be answered unread.
- Suggested work: rebalance the pair options; add two-step reasoning at hard.
- Size: S

### G10. Narrow calculation range; glossary lessons
- Severity: Low
- Kind: thin topic
- Official: Practice 6, 6–9%; a calculator is allowed.
- App: rule of 70, growth rate, 10% rule, productivity, kWh, efficiency, half-life and percent change are present and correct. Missing: unit conversion with scientific notation, per-capita and footprint figures, conservation savings (6.13). Lessons are identical across a skill's three tiers and list 8 of about 15 terms; 30 questions repeat another's stem verbatim.
- Suggested work: a few calculation families; a distinct lesson per tier.
- Size: S

## Outside the specification, wrong or unsuitable
- No wrong key and no factual error found in what was read; arithmetic in the calculation and data templates checks out.
- Dependency ratio is not in the CED: `apes-env-env-data-hard-q06`, `-q12`, `-b0009`, `apes-env-env-populations-hard-q06`. The "one hundredth of the no-death dose" rule (9 questions) also goes beyond 8.12–8.13.
- Undated statistic: "Fewer than 400 North Atlantic right whales remain" (`apes-env-env-global-hard-b0005`).
- Awkward stem: `apes-env-env-populations-medium-b0004` keys the definition of a graph as the "idea" behind a situation.
- Nothing unsuitable; American English throughout.

## Sample read
Beyond the pack: about 95 questions (18 figure questions from all six figure families, about 78 concept questions across all skills and tiers), the source of every calculation and data template, and 7 lessons. Wrong answers are written for their own question and believable; answer position and length are balanced. Explanations restate the definition, which suits recall but teaches little reasoning. Tiers differ in distractor closeness, not depth.

## Not checked
- CED topic pages 6.1–6.7 and the CED's sample questions in substance.
- How figures render in the app (alt text only).
- Every key: templates and samples were checked, not all 864 items.
- The Bluebook reference sheet.
