# Reference sheets (`content/reference/`): what was read and checked

27 December 2026.

**Status: not finished.** The College Board, SAT Suite and ACT pages could not be opened from the
machine this was written on. Everything below marked "search" rests on what web search quoted from
those pages, not on reading them. Every section of every sheet therefore carries
`"verified": false`, and `test_reference_sheets.py` fails on them as soon as its switch
`ALLOW_UNVERIFIED` is set to `False`. That has to happen before a release.

## Which exams give a sheet in 2026-27

| Exam | Gives one | What was found (all by search) |
|---|---|---|
| `sat`, `psat`, `psat89` | yes, in Math | Fall 2026 Bluebook directions: "A reference sheet, calculator, and these directions can be accessed throughout the test." The PSAT 8/9 practice tests print the same box |
| `apstats` | yes | Reference Information PDF, © 2026; course description, Fall 2026: formulas and tables for both sections |
| `apphysics1` | yes | Reference Information PDF, © 2025 |
| `apchem` | yes | Reference Information PDF, © 2025; 2026 paper: periodic table, equations and constants "can be used throughout the exam" |
| `apbio` | yes | Reference Information PDF, © 2025 |
| `apcsp` | yes | Exam Reference Information PDF |
| `apes` | yes, in Bluebook only | College Board's reference information page. The 2026 proctor guide listed it among the printed ones. **What is on it was not found, so the app has no sheet and says so** |
| `act` | no | act.org, ACT Math Formulas: the ACT does not provide a formula sheet and you cannot bring one |
| `apprecalc`, `apcalcab`, `apcalcbc`, `apmacro`, `apmicro` | no | not named on the College Board's list of exams with reference information. No sentence that says "none" was found |
| `apush`, `apworld`, `apeuro`, `apgov`, `appsych`, `aphug`, `aplang`, `aplit` | no | the same; the app says nothing about it for these |

The list is Biology, Chemistry, Computer Science A, Computer Science Principles, Physics 1, Physics 2,
Physics C (both), Statistics and, in Bluebook, Environmental Science:
https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/subject-specific/reference-information

## What the rows rest on

`sources` in each section of the JSON files gives the URLs. "2020" and "2024" are older printings of
the same sheet, used where search did not show the line on the current one.

| Sheet | Seen on the current sheet | Seen only on an older sheet or in the course description |
|---|---|---|
| Math | all areas, volumes, both special triangles, 360, 2π, 180 | |
| Statistics | mean, test statistic, confidence interval, chi-square, binomial mean and standard deviation, pooled standard error, Tables A to C | 2024: standard deviation, correlation, slope, both probability rules, random variable, ȳ = a + bx̄, two means. **Left out**: geometric distribution and slope standard error, whose topics were removed for 2026-27 (AP Statistics Revisions page) |
| Physics 1 | v = v₀ + at, the names of the constants, the prefixes, T = 2π/ω = 1/f, ideal fluids and full pipes | 2020: the rest of motion, force, energy, rotation, G, geometry, angles. Course description: g ≈ 10 (9.8 and 9.81 accepted), U_G, momentum, impulse, Δs = rΔθ, I = mr², pressure at depth. 2025 chief reader report: F_b = ρVg. Physics 2 sheet: 1 atm = 1.0 × 10⁵ Pa. Teacher's manual: continuity, Bernoulli |
| Chemistry | E = hν, c = λν, Coulomb's law, h, c, R (two), STP, 22.4 L, partial pressure, K's, pK_w, pK_a, buffer, rate laws, half-life, q = mcΔT, ΔG° (three forms), I = q/t, F | 2024: Avogadro's number, electron charge, 760 torr, K_w = K_a × K_b. 2020: density, kinetic energy, molarity, pH, pOH, 14, entropy and enthalpy sums. Course description: Beer-Lambert, total pressure, K_a, K_b, Nernst |
| Biology | standard deviation, standard error, chi-square, growth, water potential, R = 0.0831 | 2024: critical values at 0.05, Simpson's index, Hardy-Weinberg, probability, surface areas and volumes, prefixes with deci, mode, median, range. 2021-23 layout samples: pH. Lab manual: values at 0.01 |
| Computer Science Principles | every instruction in the six sections, except writing a list out in brackets | |

What is still to be read, page by page, is at the end of this file.

## Worked out rather than copied

- **z, t and chi-square tables** (`tools/content_gen/reference_tables.py`) come from the error function
  and the incomplete beta and gamma functions. The test adds up the density curves again (Simpson's
  rule) for all 700 + 444 + 420 values.
- Published values they were compared with, by search on 27 December 2026:
  - t, NIST/SEMATECH e-Handbook 1.3.6.7.2 (https://www.itl.nist.gov/div898/handbook/eda/section3/eda3672.htm):
    30 values for 1, 10, 30, 100 and unlimited degrees of freedom. All agree.
  - Chi-square: eight values at 0.05 from the AP Biology sheet, 9.21 for 2 at 0.01 (2013 scoring
    guide), 23.83 and 47.50 for 20 (AP Statistics sheet), 42.557 for 29 and 73.361, 128.422 for 99
    (NIST). All agree.
  - The Biology lab manual prints 6.64, 11.3 and 13.2 at 0.01 for 1, 3 and 4 degrees of freedom. The
    values are 6.635, 11.345 and 13.277, so the app prints 6.63, 11.34 and 13.28.
- **Common angles**: sines, cosines and tangents recomputed; 37° and 53° are the 3-4-5 triangle.
- **Constants against each other**: R in joules over R in L·atm is 101.3; R × 273.15 is 22.4; the
  electron charge times Avogadro's number is Faraday's constant; hc is 1240 eV·nm; ln 2 is 0.693.

## Atomic masses

IUPAC Commission on Isotopic Abundances and Atomic Weights, standard atomic weights 2021 (abridged
values), rounded to two places. The table was read from two Python packages that carry it,
`periodictable` 2.1.0 (it quotes https://www.ciaaw.org/atomic-weights.htm, read by its author on 6 July
2023) and `mendeleev` 1.4.0. They agree on all 84 elements that have a standard atomic weight. Seven were
also checked by search against https://www.ciaaw.org/abridged-atomic-weights.htm: H, Li, B, Cl, Zr, Pb, Gd.
The 34 elements without one show a dash.

## Our own work

The order, the section names, the labels, the notes, the drawings and the wording for the
pseudocode are ours. The official layouts were not seen.

## Still to be read

```text
1. https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/subject-specific/reference-information
   (the same page also at https://apcentral.collegeboard.org/courses/printed-reference-information-exams)
   - The full list of exams with reference information in 2026-27. The app says that Precalculus,
     Calculus AB and BC, Macroeconomics and Microeconomics give no formula sheet because search
     results do not name them on this list. The history, government, psychology, human geography
     and English exams are treated the same way (no line on screen).
   - What it says about AP Environmental Science (Bluebook only?) and the link to its sheet.

2. https://apcentral.collegeboard.org/media/pdf/ap-environmental-science-exam-reference-sheet.pdf
   (found by search; not confirmed that it is current)
   - Everything on it. No sheet is built for AP Environmental Science until this is read.

3. https://apcentral.collegeboard.org/media/pdf/ap-statistics-formula-tables-sheet.pdf  ((c) 2026)
   - Every formula. Are the correlation, slope, addition rule, conditional probability and random
     variable formulas still there after the revision? Is anything there that we lack?
   - How the four sampling distributions are written, and the names of the columns.
   - Tables A, B, C: first and last row, all column headings, how many decimals, which rows after 30.
   - Any note under the tables.

4. https://apcentral.collegeboard.org/media/pdf/ap-physics-1-equations-sheet.pdf  ((c) 2025)
   - Constants with values and units (g, G, 1 atm); the prefixes; the unit symbols; conventions.
   - The full list of equations. Not confirmed by search, so left out: center of mass, parallel
     axis theorem, work by a torque, rolling, tangential speed and acceleration, L = rmv sin(theta),
     instantaneous power, average velocity and acceleration, Torricelli, pressure as force over
     area, change of pressure with depth, conservation in collisions, spring force with a minus sign.
   - In our sheet but seen only on the 2020 sheet or in the course description: |F_s| = k|x|,
     x = A cos(2 pi f t), T = 2 pi / omega, U_G = -G m1 m2 / r, delta s = r delta theta, I = mr^2.
   - The geometry list and the table of common angles (tan 90 degrees as printed).

5. https://apcentral.collegeboard.org/media/pdf/ap-chemistry-equations-sheet.pdf  ((c) 2025)
   - The periodic table: is it in this PDF? Decimals of the masses, what stands for elements without
     a standard mass, where La and Lu are placed, element names or not.
   - The full list of equations and constants. Not confirmed by search, so left out: free energy of
     formation sum, n = m/M, kelvins from degrees Celsius, 1 volt = 1 J/C, unit symbols,
     Coulomb constant, the form of F = q1 q2 / r^2.
   - The prefixes listed. Is 1 atm = 760 torr still there? Is Avogadro's number?

6. https://apcentral.collegeboard.org/media/pdf/ap-biology-equations-and-formulas-sheet.pdf  ((c) 2025)
   - Is delta G = delta H - T delta S on it? One search said yes and another found nothing; left out.
   - The p = 0.01 row as printed; the ionization constant's description; the prefixes; the
     Simpson's index symbols; how temperature in kelvins is given.

7. https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-exam-reference-sheet.pdf
   - Every instruction, against our six sections: assignment, DISPLAY, INPUT, + - * / MOD, RANDOM,
     comparisons, NOT AND OR, IF, IF ELSE, REPEAT TIMES, REPEAT UNTIL, list forms (including the
     empty list and assigning one list to another), INSERT, APPEND, REMOVE, LENGTH, FOR EACH,
     PROCEDURE, RETURN, calls, and the robot. What is said about MOD (precedence, a at least 0).

8. https://satsuite.collegeboard.org/media/pdf/english-sat-test-directions-bb.pdf  (Fall 2026)
   https://satsuite.collegeboard.org/media/pdf/english-pn-test-directions-bb.pdf   (Fall 2026)
   https://satsuite.collegeboard.org/media/pdf/psat-8-9-practice-test-3.pdf
   - The reference sheet page of each. Is the PSAT 8/9 sheet the same, radians included?

9. https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/act-math-formulas.html
   - The sentence that says the ACT gives no formula sheet.

10. https://www.ciaaw.org/abridged-atomic-weights.htm  (nice to have)
   - Atomic masses are from two Python packages that quote this table; ten were checked by search.
```
