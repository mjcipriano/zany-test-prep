# Calculus AB and BC: topics, question families, lesson cards and free response (28 December 2026)

Log: `content/reviews/log/calc.jsonl`. Topic lists: `content/coverage/apcalcab.json`, `apcalcbc.json`.

## Read

| What | Where | Used for |
|---|---|---|
| AP Calculus AB and BC Course and Exam Description (text taken from the PDF by an earlier helper, read here) | apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf | The list of topics: 81 in AB, 111 in BC. What each topic asks for |
| The clarifications effective fall 2026 (same way) | apcentral.collegeboard.org, `ap-calculus-ab-bc-course-and-exam-description-clarifications-effective-fall-2026.pdf` | Numbers of multiple-choice questions and minutes |

From the course description:

- A sign chart alone does not earn the points for a justification; the student must tie it to a definition or a
  theorem (the advice for Unit 9 says so; the lesson on curve analysis says the same).
- The exam writes “L'Hospital's Rule.” Our lessons and questions write “L'Hôpital's rule”; the free-response tasks
  use the exam's spelling.

Looked up by the blind reader (29 December 2026), printed pages of the same description:

| Statement in a lesson card | Page |
|---|---|
| A sign chart alone is no reason | 163: students "must connect their work to a relevant definition or theorem" |
| Show the two limits before L'Hôpital's rule; do not write that a limit "= 0/0" | 79 |
| Test both endpoints of an interval of convergence and name the test | 193 (LIM-8.D.4) and the sample scoring on 224 |
| Every candidate and both endpoints for an absolute extremum | 98 (FUN-4.A.3) |
| Work that never separates the variables, or omits + C, earns few points | 129: it "severely limits the number of points". The card had said "none of the points" |

## Not looked up

- The mathematics. Keys are worked out again from the prompts by code (`test_calc_families`, `test_topics_calc`,
  `test_hard_calc`, `test_math_graphs`), or by hand where a question asks for a reason. The log says which.
- Settings and numbers in word problems are invented. None is given as a real measurement.

## What the second solving found

- `dv_definition`, hard: when the slope at the point is 0, the limit of f(x) − f(a) has the right value too. Such
  draws are dropped now.
- `washer_axis`, easy (new in this round): y = x about the y-axis made two set-ups equal. The slope is now greater than 1.
- `in_substitution`, hard: an option differed from the key by less than one part in a hundred billion (e²⁷/3). The exponent is at most 9 now.
- `ia_accumulation`: people entered a store at a negative rate for some draws. The rate stays at 0 or above now.
- `de_model`: with the letter A for the quantity the key read dA/dt = k(A − A). The constant level is L now.
- `substitution_backward`: one note said “2 ln 2 is ln 4, not ln 4.”
