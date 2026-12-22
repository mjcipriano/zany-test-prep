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

## Second reader

All 24 tasks were read (22 December 2026). Each was solved again from its prompt, but
not blind: the module was read whole, so the scoring guides were already in view. The calculator results were worked out again with separate code (mpmath, SciPy), with the value
cut off at three places beside the rounded one. No keyed number, sign or unit was wrong. Points add up to
the official totals. The course descriptions' sample questions for Precalculus and Statistics were read
through a summarizing reader: the parts and points of our tasks have the same structure, and no scenario or
function is the same.

Changed:

- Carousel figure: the letter F sat on the curve. It is now below and to the right of its point.
- Swimsuit test: the race was the 400-yard freestyle, which is not an individual event in a short-course
  yards meet; the 500 is (High School Swim Meet 101, cdn1.sportngin.com). It is now the 500-yard freestyle.
  The times, 4:50 to 5:56, are unchanged.
- Carousel and sprinkler, part B: the first row took only a positive a, though the second row accepted a
  negative one. Both rows now accept it.
- Bus waits, part A(ii): “too low” is accepted when the reason leads there (app users time their arrival).
- Maze robot, part C: quartiles read from the box plot to within about half a second are accepted, since
  the ticks are 2 seconds apart and two quartiles lie between them.
- Lemonade, part D: the interpretation row asks for the confidence level, both endpoints and the population.
- Graph of f (BC): the description for screen readers said “has 1 parts”; it now has its own text. The
  sentence comes from `figures.piecewise`, which still writes it for any other figure with one piece.

The two waves can be read with only 0 marked. The period and the greatest and least values are in the text,
the five points are evenly spaced, and the official sample question gives no scale either. All ten figures
were drawn from the app painter's own layout numbers in a separate script, not by the app. “Midline” runs
about 9 pixels past the figure's edge into the card's 16-pixel margin; look at it once in the app.

Not checked: the official pages themselves (this environment cannot open them directly).
