# AP Computer Science Principles (`apcsp`)

**Specification read:**
- *AP Computer Science Principles Course and Exam Description* (CED), V.1, effective Fall 2023: https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-course-and-exam-description.pdf
- *AP CSP Exam* page, AP Central (exam 14 May 2027): https://apcentral.collegeboard.org/courses/ap-computer-science-principles/exam
- *AP CSP 2027-28 Redesign*, effective fall 2027; says 2026-27 is not affected: https://apcentral.collegeboard.org/courses/ap-computer-science-principles/redesign
- Everything opened. The CED was read as extracted text, so its figures and block-form code were not visible.

## Verdict
The bank is accurate and faithful to the exam's text pseudocode: all 300 code and calculation keys were re-derived and none is wrong. It is not yet enough as sole preparation, because it practices two narrow things: tracing the output of short programs, and matching 136 vocabulary terms to definitions or stock situations. The exam mostly asks students to choose, correct and compare algorithms and to reason about scenarios. Big Idea 3 is half the bank against an official 30-35%.

## Coverage against the official outline
"Mock" is the expected share of the 70-question timed test, which has no per-unit quota.

| Official big idea | Official weight | App skills | App share (bank / mock) | Judgement |
|---|---|---|---|---|
| 1 Creative Development | 10-13% | `csp_development` | 7.5% / 7% | thin; 1.1 Collaboration missing |
| 2 Data | 17-22% | `csp_binary`, `csp_data` | 14.9% / 14% | thin; no data tables |
| 3 Algorithms and Programming | 30-35% | `csp_programming`, `csp_tracing`, `csp_control`, `csp_lists`, `csp_procedures`, `csp_algorithms`, `csp_robot` | 52.2% / 51% | over-weighted; tracing only |
| 4 Computer Systems and Networks | 11-15% | `csp_internet` | 7.5% / 7% | thin; vocabulary only |
| 5 Impact of Computing | 21-26% | `csp_impact`, `csp_safety`, `csp_reading` | 18.0% / 21% | good on terms; reading set small |

## Gaps

### G1. Code questions only ask for the output
- Severity: High
- Kind: skills
- Official: Practice 2 (Algorithms and Program Development) is 20-28% of the multiple choice and Practice 4 (Code Analysis) 12-19% (CED exam overview). Of 18 CED sample questions one is a plain trace; the others with code ask for the segment that does a task, the input that exposes a fault, the change that repairs a procedure, or two equivalent segments.
- App: all 201 questions with a program listing ask "What is displayed when the program runs?" (66 program shapes). Only the 23 `cp_robot_fix` items ask anything else. Nothing on 3.9 Developing Algorithms or on choosing test inputs (CRD-2.J).
- Suggested work: families that pick the correct segment, fill missing code, fix a bug, choose a failing test case, judge two segments equivalent.
- Size: L

### G2. Concept questions are vocabulary matching
- Severity: High
- Kind: skills
- Official: Practices 1 and 5 are 46-58% of the multiple choice; sample items reason about a scenario (what metadata can answer, least time on two processors from a table, a likely privacy concern).
- App: 636 questions come from 136 rows of one definition and two situations. The same situation recurs across tiers (`apcsp-csp-csp-algorithms-easy-q03`, `-medium-q03`, `-hard-q06`); tiers differ by template, not reasoning.
- Suggested work: hand-written scenario families per topic: lossless or lossy for a purpose, what a data set can show, effect of one more bit, fault tolerance in a described network, parallel time and speedup, benefit and harm of an innovation.
- Size: L

### G3. Create task and written response (the known gap)
- Severity: High
- Kind: format
- Official: Section II is 30% of the score: the Create performance task plus two written-response questions (four prompts, 60 minutes) on the student's own program. Four of six rubric rows are those prompts, so about 20% is written on exam day (my arithmetic).
- App: `exam.yaml` says the Create task is not included; nothing mentions the written response.
- Suggested work: a lesson on the task and the four prompts, and multiple-choice items judging sample answers about a short given program.
- Size: M

### G4. Weighting of the bank and the timed test
- Severity: Medium
- Kind: weighting
- Official: weights as in the table.
- App: 72 questions per skill gives Big Idea 3 seven skills. A timed test is expected to hold about 36 Big Idea 3 questions (official 21-25), about 22 code and 5 robot items.
- Suggested work: per-unit quotas; grow Big Ideas 1, 2 and 4 through G2.
- Size: S

### G5. Reference-sheet constructs never used in code
- Severity: Medium
- Kind: missing topic
- Official: the reference sheet defines RANDOM(a, b), INPUT(), list access by index and LENGTH; topics 3.4 Strings, 3.15 Random Values, 3.16 Simulations.
- App: no program uses RANDOM or INPUT, walks a list by index or handles strings; LENGTH is in 3 questions.
- Suggested work: families on possible RANDOM outputs, index loops, changing a list during traversal, string procedures.
- Size: M

### G6. Block-form code, figures and tables
- Severity: Medium
- Kind: stimulus
- Official: the reference sheet gives each construct in text and block form; CED samples use a robot grid figure, flowcharts and a table.
- App: 0 figures, 0 tables, text pseudocode only. Robot grids in text characters work (72 questions), but none asks for the program that reaches a square, and nine `cp_robot_count` items only need lines counted (`apcsp-csp-csp-robot-easy-b0001`).
- Suggested work: block rendering of existing programs, drawn grids, data tables, a network diagram.
- Size: L

### G7. Topics with no or almost no questions
- Severity: Medium
- Kind: missing topic
- Official and App: 1.1 Collaboration (only pair programming); 1.3 investigation, prototyping, acknowledging code; 2.4 clustering and classifying data; 3.17 problem versus instance; 4.1 UDP; 4.3 time calculations (two fixed speedup situations); 5.1 machine learning examples; 5.4 open data; 5.6 the kinds of authentication factor, updates, antivirus. Searches for these returned no hits.
- Suggested work: rows and scenario items for each.
- Size: M

### G8. "Select two" is all vocabulary
- Severity: Medium
- Kind: format
- Official: 8 of 70 questions take two answers; both CED samples concern code.
- App: 154 `select-two` items, all term pairings, answered by choosing one of four pairs.
- Suggested work: code-based two-answer items; a two-tick control later.
- Size: M

### G9. Lesson cards teach 80 of the 136 tested terms
- Severity: Medium
- Kind: other
- App: a concept skill's three cards are identical and list its first eight terms. Phishing, malware, redundancy, speedup, heuristic, lossy compression and 50 others are tested but never taught. No lesson presents the reference sheet.
- Suggested work: split terms over the three cards; add a reference-sheet lesson.
- Size: S

### G10. Reading sets are few and short
- Severity: Low
- Kind: stimulus
- Official: 5 questions on one passage; the CED sample is about 170 words plus flowcharts.
- App: 6 passages of 109-135 words. They are original and well keyed.
- Suggested work: ten more passages, some with a process flow.
- Size: M

### G11. Polish
- Severity: Low
- Kind: appropriateness
- App: binary options containing the digits 2 or 9 (`apcsp-csp-csp-binary-medium-b0011`, `-q04`, `-q09`); "hard" items that are one subtraction (`apcsp-csp-csp-algorithms-hard-q04`); "that situation is close" said of unrelated lines (`apcsp-csp-csp-control-hard-q06`); British wording: "tills" (`apcsp-csp-csp-internet-hard-q11`), "timetables", "transport office" (`apcsp-csp-csp-reading-hard-q06`), "organised" and "tick" in `exam.yaml`.
- Size: S

## Outside the specification, wrong or unsuitable
No wrong key found. Arguable: `apcsp-csp-csp-data-medium-q12` keys raising money online as crowdsourcing; the CED defines it as obtaining input or information. Nothing unsuitable for a teenager.

## Sample read
Beyond the pack: 60 concept questions (six per concept skill, two per tier), 20 select-two, all 30 reading questions, all 27 binary and search calculations, 11 robot questions, 9 lessons. All 201 program listings were run through an interpreter written for the exam pseudocode, and all 72 robot programs through a simulator, every offered fix included: each key is right and unique, and indexing from 1, the arrow, keywords and robot rules match the reference sheet. Answer positions are balanced and the longest option is right 20% of the time. Code explanations are stepwise and good; concept explanations restate the definition.

## Not checked
- The other concept questions one by one, and the generators' wrong-answer tables.
- Rendering of the text grid on a phone; the app was not run (timed-test shares assume a uniform draw).
- The share of block-form code on the real exam, and real difficulty beyond the 18 CED samples.
