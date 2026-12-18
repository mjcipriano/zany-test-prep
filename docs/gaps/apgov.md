# AP United States Government and Politics (`apgov`)

**Specification read:**
- AP U.S. Government and Politics Course and Exam Description, https://apcentral.collegeboard.org/pdf/ap-us-government-and-politics-course-and-exam-description.pdf, "Effective Fall 2026" (read in four parts; a short stretch near the end was cut off).
- CED Clarifications effective Fall 2026, https://apcentral.collegeboard.org/media/pdf/ap-us-government-and-politics-course-and-exam-description-clarifications-effective-fall-2026.pdf.
- AP Central course and exam pages, https://apcentral.collegeboard.org/courses/ap-united-states-government-and-politics/course and `/exam`, 2026-27 (exam: 4 May 2027, digital in Bluebook).
- Not found: multiple-choice weights by skill category.

## Verdict
The app is an accurate, even-handed vocabulary drill built from 125 concepts, with unit shares close to the official ranges. It is not yet exam-shaped: it has no stimulus where about 45% of the real multiple-choice section has one, it lacks the four foundational documents added for 2026-27, and large parts of every unit are unasked. The 14 required cases are all present, but only as one-line holdings to recognize.

## Coverage against the official outline
| Official unit | Official weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Foundations of American Democracy | 15–22% | `gov_foundations`, `gov_federalism` | 20% (144) | Thin: no Federalist No. 39, Gettysburg Address, Declaration as a concept, compromises, Article V, impeachment |
| 2 Interactions Among Branches | 25–36% | `gov_congress`, `gov_presidency`, `gov_judiciary` | 30% (216) | Thin: leadership, budget, polarization, appointments, checks on the Court, bureaucratic structure missing |
| 3 Civil Liberties and Civil Rights | 13–18% | `gov_liberties`, `gov_rights` | 20% (144) | Slightly over-weighted, yet 3.6, 3.9 and most of 3.8, 3.12, 3.13 missing |
| 4 American Political Ideologies and Beliefs | 10–15% | `gov_ideology` | 10% (72) | Thin: 4.1 core values, 4.3, 4.4, 4.6, 4.10 missing |
| 5 Political Participation | 20–27% | `gov_participation`, `gov_elections` | 20% (144) | Thin: 5.4, 5.5, 5.7, 5.13 missing; 5.11 and 5.12 one or two terms |

## Gaps
### G1. No data, text or visual stimulus
- Severity: High
- Kind: stimulus
- Official: Section I (55 questions, 80 minutes) has 5 quantitative sets of 2–3 questions (graphs, charts, tables, maps, infographics), 2 text sets of 3–4 (foundational documents and other texts) and 3 visual sets of 2 (maps, cartoons, infographics); about 30 questions stand alone (CED, Exam Information). That is 22–29 stimulus questions, about 45%; 16–21 (29–38%) are data or visual.
- App: 720 questions, 0 figures, 0 tables, 0 passages; median stem 18 words. `exam.yaml` admits this.
- Suggested work: sets of 2–4 questions on drawn bar and line charts (turnout by age, approval, party identification, incumbent re-election), electoral and district maps, tables (spending, polls with margins of error), and original 100–200-word passages in the manner of the documents. Use invented or clearly dated data. Cartoons are out of reach.
- Size: L

### G2. Four required documents added for 2026-27 are absent
- Severity: High
- Kind: out of date
- Official: Clarifications, Fall 2026: Emancipation Proclamation (EK 3.12.A.1), Federalist No. 39 (EK 1.7.A.1), Gettysburg Address (LO 1.1.A), core principles of Smith's *Wealth of Nations* (EK 4.1.A.1, free enterprise). The list is now 13 documents.
- App: zero hits for all four in questions and lessons. The Declaration appears only as an example of "natural rights" (3 questions).
- Suggested work: add the four, plus the Declaration and the Thirteenth Amendment, as concepts.
- Size: M

### G3. Large parts of each unit have no questions
- Severity: High
- Kind: missing topic
- Official: topics 1.4–1.6, 2.2–2.3, 2.5–2.7, 2.11–2.12, 3.6, 3.8–3.9, 3.12–3.13, 4.1–4.6, 4.10, 5.3–5.5, 5.7, 5.10–5.13.
- App: 12–14 concepts per skill. Zero hits for: Shays' Rebellion, Great Compromise, Article V, impeachment, Speaker and party leaders, mandatory and discretionary spending, polarization, divided government, commander in chief, Cabinet, State of the Union, social media, Twenty-Second Amendment, patronage, issue networks, Miranda, right to privacy (*Griswold*, *Roe*, *Dobbs*, all named in 3.9), Eighth Amendment, metadata, core values, generational effects, benchmark polls, third parties, realignment, disclosure rules, media roles and partisan media. Senate confirmation appears only as one checks-and-balances situation.
- Suggested work: about 60 more concepts, weighted to Units 2 and 5.
- Size: L

### G4. Required cases and documents are recognized, never applied
- Severity: High
- Kind: skills
- Official: SCOTUS Application asks for facts, reasoning, holding and comparison with a non-required case; Source Analysis asks for a document's claims and reasoning.
- App: all 14 current cases are present (*Roe* is correctly not treated as required), each as a one-line holding plus two one-sentence descriptions, and each is the keyed answer in only about 4–9 questions. No non-required case is named anywhere. Seven documents (Articles, Brutus No. 1, Federalist Nos. 10, 51, 70, 78, the Letter) are tested as a one-line thesis; none is quoted.
- Suggested work: per case, questions on facts, clause and reasoning, plus short non-required cases to match.
- Size: M

### G5. No free response
- Severity: High
- Kind: format
- Official: four questions, 100 minutes, 50% of the score (12.5% each): concept application, quantitative analysis, SCOTUS comparison, argument essay.
- App: none. Substitute: multiple-choice sets that walk through each task (best thesis, best evidence from a named document, best rebuttal).
- Size: M

### G6. Every hard "two situations" question can be answered without reading it
- Severity: Medium
- Kind: accuracy
- Official: not applicable; the project's own rules forbid give-away patterns.
- App: in 84 of 84 comparison questions the key is the option whose two parts each recur most among the options (for example `apgov-gov-gov-presidency-hard-q07`, `apgov-gov-gov-ideology-hard-b0007`).
- Suggested work: build the wrong options so each label appears equally often.
- Size: S

### G7. Tiers differ in format, not difficulty
- Severity: Medium
- Kind: level
- Official: harder questions ask for effects and reasoning in unfamiliar scenarios.
- App: 216 distinct one-sentence situations serve all 720 questions; 101 are stems in more than one tier and 50 hard stems repeat medium stems word for word. Easy term-matching often has one option of the right kind (`apgov-gov-gov-rights-easy-q04`).
- Suggested work: cause-and-effect families; near-miss distractors.
- Size: M

### G8. Lessons are a partial glossary
- Severity: Medium
- Kind: other
- App: 30 lessons are 10 cards repeated across tiers, each listing 8 of 12–14 definitions. Federalist No. 10, Brutus No. 1, the Articles and eight required cases (among them *McCulloch*, *Lopez* and *Citizens United*) appear in no lesson.
- Suggested work: one card per case and document; different content per tier.
- Size: M

### G9. Statements that later events have changed
- Severity: Medium
- Kind: out of date
- App: a minority blocking "a nomination" as the filibuster example (`apgov-gov-gov-congress-hard-q06`, `-hard-b0011`), and cloture as "requiring 60 senators" without limiting it to legislation; nominations have needed a simple majority since 2013 and 2017. The Voting Rights Act is given with federal oversight and no mention of *Shelby County* (2013) (`apgov-gov-gov-rights-hard-b0001` and 14 others). *Schenck* is taught without saying that "imminent lawless action" replaced its test. Turnout "about 60 percent" (`apgov-gov-gov-participation-medium-q11`) is below 2020 and 2024.
- Suggested work: reword.
- Size: S

### G10. Unit 3 slightly high, Unit 5 at the floor
- Severity: Low
- Kind: weighting
- Official: Unit 3 13–18%, Unit 5 20–27%.
- App: 20% each.
- Suggested work: put new concepts into Units 2 and 5.
- Size: S

## Outside the specification, wrong or unsuitable
- Nothing outside the course, unsuitable, or non-American in usage was found.
- `apgov-gov-gov-liberties-easy-q03`, `-medium-b0003`: "struck down a city's handgun ban" for *McDonald* is loose; the Court incorporated the right and remanded.
- `apgov-gov-gov-foundations-hard-q12`: "Voters choose members of Congress" is also a fair example of popular sovereignty (arguable second answer).
- Balance: no officeholder, party in power, or year after 2010 is named, and contested policy is not judged. Minor: only Democrats are named in the closed-primary example (`apgov-gov-gov-elections-easy-q06`); "liberal" is defined with "protecting personal freedoms" and judicial activism with "to protect rights", slightly kinder wording than their counterparts get.

## Sample read
Beyond the pack: 60 questions (two per skill per tier), the concept table in `gov_gen.py`, the written wrong definitions and 8 lessons; all 720 were scanned by script. Written wrong definitions are good and often describe real neighboring cases. Situation-based wrong answers are other concepts' examples, so elimination is easy. Explanations restate the definition and never say why a wrong option is wrong. Answer positions are balanced; the longest option is correct 24% of the time.

## Not checked
- Multiple-choice weights by skill category.
- How the timed test draws its 55 questions (assumed evenly by skill).
- *Louisiana v. Callais* (decided 29 April 2026): seen in search titles only; the app does not mention it, but it bears on any new *Shaw* or topic 3.12 questions.
- Whether CED topic 3.13 reflects the 2023 admissions ruling.
- The generators were read, not run.
