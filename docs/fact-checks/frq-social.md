# Notes: free-response tasks for the social-science exams (frq-social)

`tools/content_gen/frq_social.py`, tests in `tools/tests/test_frq_social.py`. Written 22 December 2026.
Fifteen tasks: Macroeconomics 4, Microeconomics 4, Psychology 3, Human Geography 4. In each list the
first tasks are one complete Section II in exam order and the last one is the extra.

## The format, and where it was read

All pages were read through WebFetch, which returns a small model's account of the page and not its
text. The rubric rows follow the official count and kind of points; the wording is ours. No released
question was opened by the writer (the second reader looked at two scoring guidelines; see below).

| Exam | Official Section II | Pages |
|---|---|---|
| Macroeconomics (7 May 2027), Microeconomics (4 May 2027) | 3 questions, 60 minutes including a 10-minute reading period; one long (10 points, half the section), two short (5 points each). Points: assertions 10–20%, explanations 25–35%, numerical work 10–25%, graphs 30–50% (these shares were read in the Macroeconomics CED only). Answers handwritten in a paper booklet. Four-function calculator on both sections | AP Central exam pages; both CEDs (effective Fall 2026), sample questions and scoring guidelines; AP calculator policy page |
| Psychology (14 May 2027) | 2 questions, 70 minutes. Article Analysis Question: one summarized source, 25 minutes (10 of them reading), 7 points, parts A to F with 2 points on F. Evidence-Based Question: three summarized sources, 45 minutes (15 reading), 7 points: A 1, B(i) 1, B(ii) 2, C(i) 1, C(ii) 2; the second piece of evidence comes from another source and the second idea is a different one | AP Central exam page; CED |
| Human Geography (3 May 2027) | 3 questions, 75 minutes, 7 points each in parts A to G; no stimulus, one, two; at least one question on scale (exam page; the CED says two of the three) | AP Central exam page; CED |

- **Minutes that are ours.** No official page read gives minutes for each question in economics or Human
  Geography. The section's time is divided by points: 30, 15 and 15 minutes (reading included), and 25 each.
- The economics exam instructions PDF would not open, so any timing advice in it was not seen.
- The CED text says the reserve market graph has axes "Policy Rate" and "Quantity of Reserves" and curves DR
  and SR; its shape was not described. The rubric uses the shape already in the app's `ag_reserves`.
- Points for graphs in the section: 8 of 20 in each economics exam.
- "Survey" alone does not earn part A of the second article task. That is a strict reading of ours.

## Real-world claims in the model answers

"W:" is the English Wikipedia article of that title.

| Claim | Read | Result |
|---|---|---|
| The Scottish Parliament was set up after a referendum in 1997 | W: Devolution | confirmed |
| Bougainville, an island region of Papua New Guinea, voted for independence by a very large majority in 2019 | W: 2019 Bougainvillean independence referendum (98.31%, not binding) | confirmed |
| Supporters of Catalan independence complain that Catalonia pays more in taxes than it gets back | W: Catalan independence movement | confirmed; given as a complaint, without a figure |
| Belgium moved from a unitary to a federal state between 1970 and 1993; Dutch and French speakers | W: Belgium | confirmed |
| The European Central Bank sets interest rates for the euro area | W: European Central Bank | confirmed |
| EU members cannot make their own trade agreements | W: Common commercial policy (EU) | cut: "mixed agreements" are an exception |
| Hungary: tax exemptions for mothers of several children, help with housing loans | W: Natalism | confirmed |
| Stages 4 and 5 of the demographic transition | W: Demographic transition | confirmed (stage 5 is used by some scholars) |
| Edge cities: offices, stores and entertainment outside the old downtown, often where highways meet | W: Edge city | confirmed (Tysons, at a highway interchange) |
| An urban growth boundary may raise housing prices | W: Urban growth boundary | changed to "may": studies disagree |
| Export processing zones: inputs without tariffs, lower taxes | W: Export processing zone | confirmed |
| Gender Inequality Index: 0 is equality, 1 the worst | W: Gender Inequality Index | confirmed |
| Rostow: one sequence for all, based on Western history | W: Rostow's stages of growth | confirmed |
| The spacing effect; normative social influence; self-efficacy and its sources | W: Spacing effect, Normative social influence, Self-efficacy | confirmed |
| Migrant workers are mostly of working age; new migrants are most often in their twenties | ILO news page "Global labour migration increases by five million" (2019: 86.5% aged 25 to 64, 10% aged 15 to 24); UN DESA Technical Paper 2011/1 (inflows peak at 23 to 27 in the countries studied) | confirmed by the second reader |

Economics questions state no real-world facts. Standard textbook relations (multipliers, crowding out, bond
prices, shutdown rule) and the other psychology terms named as acceptable in the EBQ rubric (reinforcement,
extinction, overjustification effect, social comparison, observational learning) were not looked up.

## Invented material

Norvania, Kestria, Tavara, Ostria, Brightwell Ferries, Paloma's shop, the lake, the tulip industry, Country K,
Carrow, Countries A, B and C, and all five studies are invented; the psychology stimuli say so on screen. The
tests recompute p values from the printed means, standard deviations, correlations and sample sizes (normal
approximation) and check that the table of stress scores fits r = −.46.

## Limits

- Every economics part that asks for a drawn graph has one with its model answer (`answer_stimulus`): 17 parts,
  19 figures. The two pairs of side-by-side graphs are shown one under the other, since a phone is too narrow for both.
- The population pyramid and the 19 economics graphs were looked at in rough drawings made from their own
  coordinates, not in the app. The other three figures were not looked at.

## Second reader

22 December 2026, a new Claude session that had not written the tasks. All 15 were answered from the prompts and
stimuli before the scoring guides and model answers were opened. No number, sign or conclusion in a model answer was
wrong, and no task was impossible or ambiguous. The reading was not fully blind: these notes, the tests
(which hold many of the numbers) and part of the figure code had been read first. The reader may share the writer's
blind spots, and no teacher has read the tasks.

| Task | Found | Now |
|---|---|---|
| Reserves, A | the row refused "raise its administered rates" unless interest on reserves was named; the official 2025 guidelines accept either | accepted; the discount rate alone is still refused (the official pages do not say) |
| Frame shop, B | comparing total profit is a correct method, and the row refused it | accepted ($120 with four workers, $110 with three or five; tested) |
| Fertilizer, B | an answer about the bags between Qs and Qm is correct and was not mentioned | accepted |
| Recession D(i), D(ii), E(i); energy E; tulips C(iii) | no word on answers consistent with an earlier slip, unlike the neighboring parts | consistent answers earn the point (our choice: the two official guidelines read state no such rule) |
| Frame shop D, tulips A(i) | the words described a dashed line running across to the second graph; the figures are stacked and have none | "at the same height" |
| Teacher support, F | row 1 could be read as asking for both correlations, which row 2 already does | one result is enough for row 1 |
| Both article tasks | the note said "the school"; the teacher study has no single school | "the people who took part" |
| Clinic words, E | no prior Haitian Creole or French is a usable detail of the sample | listed |
| Aging country, F | the row could be read as asking for ages 20 to 39 only | working-age adults, above all young ones |

- The 19 economics figures were drawn again from their coordinates with matplotlib and compared with the rubric and the model
  answer: each shows every curve and label asked for. They were not seen in the app.
- For the reserves question the reader had two official 2025 scoring guidelines and the CED's monetary policy pages
  searched through WebFetch for the wording accepted. Nothing was taken from them.
- Left as they are: recession B(ii) refuses "the tax multiplier is smaller" with no reason, and "survey" alone does not earn
  part A of the teacher study. Both are stricter than an official reader might be.
