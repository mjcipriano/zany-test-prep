# v3.21: math of the SAT, PSAT/NMSQT and PSAT 8/9

Read on 28 December 2026: *Assessment Framework for the Digital SAT Suite*, version 4.0 (September 2026),
Appendix B, Tables A35 to A38, and Tables 16 to 20
(https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf).

| Statement | What the framework says | Used for |
|---|---|---|
| The testing points of each test | Tables A35 to A38, one column a test | `content/coverage/*-math.json`, `exam_plans.py`, `teaching_suite.py` |
| Center and spread | "mean, median, and range" and standard deviation; no quartiles, no mode | both removed from the three tests |
| Absolute value | "linear absolute value equations in one variable"; no inequalities | `ab_inequality` removed; three types now ask for the equation |
| Standard deviation on the PSAT 8/9 | Table A37: "including distributions with different means and the same standard deviations" | `sg_two_spreads`: two data sets compared by eye, nothing calculated; on the SAT and the PSAT `st_compare_tables` and `st_spread` |
| Counting, diagonals of a polygon | on no list | `pb_counting` (easy, hard) and `ap_diagonals` removed |
| Parallel and perpendicular lines | in the PSAT 8/9 column too (Table A35, equation of a line) | kept there |
| Compound growth, linear against exponential, zeros of polynomials | not in the PSAT 8/9 column | removed from that test |
| A list of formulas during the math section | "students have access to a list of common formulas" | card `area_volume` |

The ACT keeps everything that was removed.

## Kept, although no list names it

- SAT and PSAT: quadratics in x² (`ne_quartic`; the list has polynomial equations "written in factored form"),
  two draws in a row (`pb_compound`), average rate of change of a curve, tables to read (`da_*`).
- PSAT and PSAT 8/9: exponent rules with whole numbers; on the PSAT 8/9 also `ex_periods` and angle pairs.
  Without them a skill would have too few types.
- PSAT: margin of error. The framework leaves it out, other official pages have it (`v320-psat.md`).

## Not checked

- Settings and prices in word problems are invented; only their size was made plausible.
