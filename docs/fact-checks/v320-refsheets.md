# Reference sheets (`content/reference/`): what was read and checked

27 December 2026. Every official document below was downloaded from its owner's site and read,
the formulas on the rendered pages, and compared with ours row by row. All 37 sections are
`"verified": true`; `test_reference_sheets.py` lets nothing else through.

## Official documents

| Document | Edition | File dated (posted copy changed) |
|---|---|---|
| [Which AP Exams have reference information](https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/subject-specific/reference-information) | web page | read 27 Dec 2026 |
| [AP Statistics](https://apcentral.collegeboard.org/media/pdf/ap-statistics-formula-tables-sheet.pdf) | © 2026, for the course revised in fall 2026 | 11 Sep 2026 (25 Sep 2026) |
| [AP Physics 1](https://apcentral.collegeboard.org/media/pdf/ap-physics-1-equations-sheet.pdf) | © 2025 | 15 Sep 2025 (25 Sep 2026) |
| [AP Chemistry](https://apcentral.collegeboard.org/media/pdf/ap-chemistry-equations-sheet.pdf) | © 2025 | 6 Oct 2025 (25 Sep 2026) |
| [AP Chemistry course description](https://apcentral.collegeboard.org/media/pdf/ap-chemistry-course-and-exam-description.pdf), Appendix 1: periodic table | © 2024, V.1 | 16 Jul 2025 (24 Jun 2026) |
| [AP Biology](https://apcentral.collegeboard.org/media/pdf/ap-biology-equations-and-formulas-sheet.pdf) | © 2025 | 15 Sep 2025 (25 Sep 2026) |
| [AP Computer Science Principles](https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-exam-reference-sheet.pdf) | © 2025 | 15 Sep 2025 (25 Sep 2026) |
| AP Environmental Science: [2025 paper, set 1](https://apcentral.collegeboard.org/media/pdf/ap25-frq-environmental-science-set-1.pdf), [2026 paper](https://apcentral.collegeboard.org/media/pdf/ap26-frq-environmental-science.pdf), [exam page](https://apcentral.collegeboard.org/courses/ap-environmental-science/exam) | directions only | read 27 Dec 2026 |
| [SAT Bluebook directions](https://satsuite.collegeboard.org/media/pdf/english-sat-test-directions-bb.pdf), page 8 | Fall 2026 | 12 Aug 2026 (13 Aug 2026) |
| [PSAT/NMSQT Bluebook directions](https://satsuite.collegeboard.org/media/pdf/english-pn-test-directions-bb.pdf), page 8 | Fall 2026 | 12 Aug 2026 (13 Aug 2026) |
| [PSAT 8/9 Practice Test 3](https://satsuite.collegeboard.org/media/pdf/psat-8-9-practice-test-3.pdf), page 28 | 2026 | 8 Apr 2026 (28 Apr 2026) |
| [ACT math formulas](https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/act-math-formulas.html) | web page | read 27 Dec 2026 |

College Board's list links to these AP files and says they are the booklets it will print and send to
schools in the spring, so they are the ones for May 2027. The Computer Science Principles course is
being redesigned for 2027-28 and its pseudocode will change with it.

## Who gives a sheet

- **Listed by College Board**: Biology, Chemistry, Computer Science A, Computer Science Principles,
  Physics 1, Physics 2, both Physics C exams, Statistics and Environmental Science ("available only in
  Bluebook").
- **Not listed, so none**: Precalculus, Calculus AB and BC, Macroeconomics, Microeconomics and the
  history, government, psychology, human geography and English exams. The page is written as the full
  list ("for each applicable subject"). The exam pages of Precalculus, Calculus AB and Macroeconomics
  were read too: they have no "Reference Information" section, which the Statistics and Environmental
  Science pages do have.
- **ACT**: "No. The ACT doesn't provide a formula sheet for the math test, and you can't bring your own."
- **SAT, PSAT/NMSQT, PSAT 8/9**: the same sheet in all three, line for line.

## What was wrong in the first version, written from search results

| Sheet | Removed (not on the official sheet) | Added or changed |
|---|---|---|
| Math | nothing | nothing: all 14 entries agree |
| Statistics | correlation, slope from the correlation, ȳ = a + bx̄, "use the standard deviation if you know it" (all from the 2024 sheet) | s instead of s_x and its second form, SE for standard errors, the page on typing answers |
| Physics 1 | g = F/m, \|F_s\| = k\|x\|, T = 2π/ω, I = mr², Δs = rΔθ | g is 9.8 m/s² and 9.8 N/kg (we had "about 10"); 16 equations, among them center of mass, power, parallel axis, rolling, gauge pressure; F_s = −kΔx; s = rθ; nano and pico; unit symbols; three conventions |
| Chemistry | charge of the electron | combined gas law, n = m/M, free energy of formation, pK_w = 14, unit symbols and conversions |
| Biology | pH | kelvins from °C, i = 1.0 for sucrose, mean, symbols |
| Computer Science Principles | nothing | empty list, copying a list, aList[i] ← aList[j], order of operations, the limits on MOD, procedures without parameters |
| Environmental Science | | new |

## Where ours still differs, on purpose

- **Order, labels, notes, drawings, examples and explanations** are our own.
- **tan 90°** is "undefined" here; the Physics sheet prints ∞, and a note says so.
- **Four table cells**. All 1,564 cells of Tables A to C were compared by program: 1,560 are the same. In
  four the printed last digit is not the nearest one, and ours is: t for 18 at .001 (3.610 against
  3.611; the value is 3.61048), t without limit at .20 (.842 against .841) and at .001 (3.090 against
  3.091), chi-square for 5 at .001 (20.52 against 20.51; the value is 20.51501).
- **Element names** are added; the exam's table has none, and the sheet says so. All 118 numbers, symbols,
  places and masses were compared by program with Appendix 1 and agree. Two masses are given as
  printed there although IUPAC's round differently: Mg 24.30 (24.305) and Eu 151.97 (151.964).
- **Environmental Science**. The sheet itself could not be read: College Board does not post it, and
  Bluebook was not opened. The 2026 paper calls it "Reference information, including directions and
  options for how to enter symbolic notation using your keyboard"; the Biology, Chemistry and
  Statistics papers of the same year name equations or formulas there, this one does not. Our table
  gives the six typing rules printed in the 2025 paper's directions, with our own examples, and the
  page says all this. Whoever has Bluebook should open the test preview and compare.

## Worked out rather than copied

- **z, t and chi-square tables** (`tools/content_gen/reference_tables.py`) come from the error function
  and the incomplete beta and gamma functions. The test adds up the density curves again (Simpson's
  rule) for every value, and compares 30 values of t with the NIST/SEMATECH e-Handbook, 1.3.6.7.2
  (https://www.itl.nist.gov/div898/handbook/eda/section3/eda3672.htm, by search).
- **Common angles**, the constants against each other (R in two units, 22.4 L, Faraday's constant and
  Avogadro's number, hc) and the typed forms of formulas are recomputed in the test.

## Atomic masses

IUPAC Commission on Isotopic Abundances and Atomic Weights, standard atomic weights 2021 (abridged
values), read from two Python packages that carry the table, `periodictable` 2.1.0 (quoting
https://www.ciaaw.org/atomic-weights.htm) and `mendeleev` 1.4.0, which agree on all 84 elements that have
one; then compared with the exam's own table as said above.
