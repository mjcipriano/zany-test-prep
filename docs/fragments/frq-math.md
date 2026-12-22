# Free response: Calculus AB, Calculus BC, Precalculus, Statistics

Module `tools/content_gen/frq_math.py`, tests `tools/tests/test_frq_math.py`. 24 tasks: one Section II per
course and one task more (AB 6 + 1, BC 6 + 1, Precalculus 4 + 1, Statistics 4 + 1).

## Formats read (21 and 22 December 2026, through a summarizing reader, not the raw pages)

| Course | Claim | Page | Result |
|---|---|---|---|
| Calculus AB, BC | Six questions, 90 minutes, 50%: Part A two questions, 30 minutes, graphing calculator required; Part B four questions, 60 minutes, no calculator; at least two in a real-world context | apcentral `/courses/ap-calculus-ab/exam`, `/courses/ap-calculus-bc/exam`; course description, Exam Overview | confirmed |
| Calculus AB, BC | Nine points a question | Scoring guidelines of the sample questions in the course description. The overview itself does not state it; one sample prints a part heading that disagrees with its own total of 9 | confirmed from the samples only |
| Calculus AB, BC | The fall 2026 clarifications change only the multiple-choice counts and times | `ap-calculus-ab-bc-course-and-exam-description-clarifications-effective-fall-2026.pdf` | confirmed |
| Precalculus | Four 6-point questions, each with two points in A, B and C; Part A (Function Concepts; Modeling a Non-Periodic Context) with a calculator, 35 minutes; Part B (Modeling a Periodic Context; Symbolic Manipulations) without, 35 minutes | exam page, student assessment page, course description, `ap-precalculus-ced-clarification-and-guidance-effective-fall-2026.pdf` | confirmed; each part was 30 minutes before |
| Precalculus | Question 2 lost its part B(iii), and part C was widened | the same clarification document; the current sample question in the course description | confirmed; the task here follows the current sample's structure |
| Statistics | Four 10-point questions in 90 minutes, 50%, calculator allowed throughout: Practices 1 and 2; Practices 3 and 4; Inference (a test or an interval); Practices 2, 3 and 4 | exam page, student assessment page, future-revisions page, course description | confirmed; the gap report was right |

No page gives a time for a single question. `minutes` divides the official time of the part: 15 in Calculus,
17 and 18 in Precalculus (35 for two), 22 and 23 in Statistics (90 for four). Calculus has no official names
for its question types, so `kind` names the part and its calculator rule.

The scoring guides follow the official structure (what kind of step earns a point, how many points a part
holds) in our own words. No scenario, data or rubric was taken from a released question. Short standard
instructions (“Justify your answer,” “Show the work that leads to your answer”) are the ones every exam uses.

## Real-world claims

All settings, people and data are invented, and none is given as a finding or a named place. Nothing in the
prompts states a fact that needed a source. The models (a cooling kiln, a logistic trout population, a
sinusoidal sprinkler) are given to the student as models.

## Checks

- The test works out every keyed number again from the functions, tables and figures in the prompts, with
  Simpson's rule, bisection, differences and its own t and chi-square tails, and looks for it in the model
  answer. It also checks points, minutes, calculator flags, skills and figures.
- Sensor B's box plot, mean and standard deviation are consistent: the test holds a set of 20 whole-second
  times that has all of them.
- Not done: the figures were not drawn by the app. The seven line graphs were looked at in a rough plot of
  the same data only; the two Precalculus waves mark only 0 on each axis, a layout no earlier figure uses,
  so look at those first. The dot plots and the box plot were checked as data.
- Not done: a blind second reader.
