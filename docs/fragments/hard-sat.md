# Hard math for the SAT suite (`hard-sat`)

416 questions tagged `multistep`: SAT 192 (8 for each of 24 skills), PSAT 144 (6 for each), PSAT 8/9 80
(4 for each of 20 skills). 87 families in `hard_sat_algebra.py` (with the shared parts), `_advanced`, `_data`
and `_geometry`; `hard_sat.py` holds the plan of who takes what. Each question's numbers are drawn; no
question is adapted from a real one. All settings (shops, clubs, surveys, studies) are invented.

## What the builder does

- **Answer first.** The answer is drawn and the numbers are built around it. Each wrong option is the
  result of one slip, and its note names the slip.
- **Rank.** `number()` picks three wrong values so that the right one is as often lowest as highest.
  When the answer is a whole number, whole wrong values are preferred: one whole number among
  fractions would give it away.
- **Different structures.** `varied()` takes, of up to eight draws, the wording least like those the exam
  already has from that family.
- **No question in two exams.** Each exam may use only a third of all possible draws, by checksum.
- **Typed answers.** About three numeric questions in ten, 96 of the 416 in all (`hard_tasks.typed`, new).

## Sources read (22 December 2026)

| Claim used | Page | Result |
|---|---|---|
| Top math bands (610-670, 680-800): constants to find, a form that shows a feature, translations, conditional probability, effects of changed data, circles, complementary angles, radians | Skills Insight for the digital SAT Suite, https://satsuite.collegeboard.org/media/pdf/skills-insight-digital-sat-suite.pdf | confirmed (read through a summarizing reader) |
| About 25% of Math is typed, up to 5 characters and a minus sign | Assessment Framework 4.0, sections 4.1 and 5.1.15, https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf | confirmed |
| PSAT 8/9 has no trigonometry, circles, rational or radical equations, or evaluation of claims | the same, section 4.4.1 and tables 16 to 18 | confirmed |
| PSAT 8/9 leaves out the discriminant, equations and systems with no or infinitely many solutions, transformations, predictions from a line | the same, tables A35 to A38 | read, but the extracted text runs the three columns together; two readings differed on similarity and on estimates from a sample, so both are left out |
| Absolute value equations are not in the PSAT 8/9 column | the same, table A36 | read once, same caution; left out |
| PSAT/NMSQT has no circles, margin of error or evaluation of claims | the same, table 17 and section 4.4.1 | confirmed. The PSAT gets 6 circle questions all the same, because the app's PSAT has that skill: delete the third column of the `circles` rows in `PLAN` to drop them |

Geometry and unit facts used (1 yard = 3 feet, 1 cubic meter = 1,000 liters, Celsius from Fahrenheit) are
stated in the prompts.

## Checks

- `tools/tests/test_hard_sat.py` has a check for every family that tries each option against the stored
  prompt, table or figure (putting it back, counting, or drawing the figure in coordinates). It covers all
  416 questions, not a sample, and every fourth of 300 draws of each family. It reads the stored content
  when that has been generated and otherwise draws the same questions.
- The same 300 draws go through `tools/audit/automated_checks.py` and the question schema.

## Found while writing, worth a rule

- |px + b| = rx + c with p > r has two solutions or none, never exactly one, so a draw of that form alone
  makes "both" the answer every time. A family that asks "which are solutions" needs a form for each case.
- A letter used for a unit of time (y for years) must not also be a variable of the equation.
- Two exams that draw from one family with different seeds still share a question now and then (three of
  416 here) unless something keeps them apart.

## Not done

- No graph was looked at as a rendered picture. The two families with figures (`da_line`, `sp_points`) use
  the existing line graph and scatterplot builders.
- The lessons do not teach the new forms, and the practice tests do not ask for the tag `multistep` yet.
- Real difficulty was judged by structure, not by student data.
