# ACT Math, December 2026 (v3.21)

Review log: `content/reviews/log/actmath.jsonl`. List of topics: `content/coverage/act-math.json`.

## The official list of topics

Read on 2026-12-28: "Design Framework for the ACT Enhancements", ACT Research Report R2519, February 2026,
https://www.act.org/content/dam/act/unsecured/documents/R2519-Design-Framework-for-the-ACT-Enhancements-2026-02.pdf

Table 1.9 (pages 45 to 48) names the reporting categories of the enhanced mathematics test and the knowledge
and skills each one assesses. The 48 topics of the coverage list follow its rows; their titles are shortened.
The bank had no question on irrational numbers, congruence and proof, constructions, histograms, box plots,
dot plots, normal distributions, margin of error, simulation, or the limits and the improvement of a model,
and fewer than four on inverse functions, ellipses, and quadratic inequalities. `tools/content_gen/topics_act.py`
adds them.

## What was solved again

`tools/tests/test_math_act_solved.py` reads only the prompt (and the table shown with it) and finds the answer
by another route than the generator, for the 42 types of `math_act.py`, the five matrix types of `gaps_gen.py`,
and six of the eight new types and the hard tier of a seventh. Of 24,750 draws (150 of each tier) it read
24,000, and every key agreed. The 750 it does not read are written questions: `ge_construct`, and the easy
and medium tiers of `ge_reasoning`. Their keys were worked through by hand.

`tools/tests/test_hard_act.py` does the same for the 123 structures of `hard_act.py`: 24,600 draws before the
edits of this round and 3,075 after them, no key wrong.

## Statements about the world

| Statement | Where | Checked |
|---|---|---|
| Decibels; liter and centimeters; yards, inches, ounces, quarts; Fahrenheit | `hard_act.py` | in `hard-act.md`, by an earlier review; the pages were not opened again |
| pH, earthquake magnitude, decibels; the distance of stars and the speed of light | `lg_word`, `np_scientific` | from memory; the formula is given in the question |
