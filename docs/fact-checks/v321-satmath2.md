# Statistics statements in the computed math types (December 2026, v3.21)

The computed types of `typed_gen.py`, `hard_sat*.py`, `gaps_gen.py` (`ne_`, `si_`) and `psat_math.py`
use invented settings; their answers follow from the numbers shown and were worked out again by
`tools/tests/test_typed.py`, `test_typed_solved.py`, `test_gaps_solved.py`, `test_hard_sat.py` and
`test_suite_split.py`. A few of them rest on a statement of statistics. Those were compared with the
College Board's own wording, read in full on the pages named:

AP Statistics Course and Exam Description,
https://apcentral.collegeboard.org/media/pdf/ap-statistics-course-and-exam-description.pdf

| Statement, and the types that use it | Where |
|---|---|
| Results from a random sample apply to the population it was drawn from, and only to that (`si_generalize`, `si_design`, `si_scope`) | 1.10.E.2, 1.10.E.4, PDF page 52 |
| People who volunteer, or who are easy to reach, may differ from the rest (`si_generalize`, `si_design`) | 1.12.A.2, 1.12.A.4, 1.12.A.6, page 55 |
| Without assigned groups another variable can explain a difference, so there is a link but no shown cause (`si_design`, `si_scope`) | 1.10.D.5, page 52 |
| Random assignment makes the groups alike and allows a conclusion about cause (`si_design`, `si_scope`) | 1.13.A.7, page 57; 1.13.D.1, page 59 |
| A larger sample has a smaller margin of error, other things equal (`si_margin`, `si_compare`, `si_samples`) | 3.4.C.2, page 96; 4.3.C.2, page 132 |
| A margin of error gives plausible values of the mean or the percent, not of single items (`si_margin`, `si_compare`, `si_bounds`, `si_poll`, `ps_margin`) | 4.3.B.1, page 132 |
| The standard deviation is a typical deviation of the values from their mean (`st_spread`) | 1.7.B.4, page 45 |

The size of the margins shown (`si_estimate`, `si_poll`, `si_bounds`) is 1.96 · √(p(1 − p)/n) in whole
percentage points, computed for each question.

Not checked against a source: how fast a town, a lake or an orchard usually changes, what a taxi or a
crate of bottles costs or weighs. The ranges in `typed_gen.py` (`_GROW`, `_FALL`, `_FITS`) are the
writer's judgment of what a reader finds believable; no question states them as facts.
