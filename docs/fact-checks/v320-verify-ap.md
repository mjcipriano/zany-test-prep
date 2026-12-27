# AP Central, read at last: eleven courses checked against the official PDFs

27 December 2026. `apcentral.collegeboard.org` could be opened, so the claims marked "search result only" in
`v320-hl-math.md`, `v320-hl-science.md` and `v320-hl-data.md` were read in the PDFs themselves (text by pdftotext, two
pages as images). Page numbers are the printed ones; "CED" is the Course and Exam Description. Everything is under
`https://apcentral.collegeboard.org/media/pdf/`.

## Documents and editions

| Course | CED (file) | Edition on the cover, date of the file | Changes published for 2026-27 |
|---|---|---|---|
| Calculus AB, BC | `ap-calculus-ab-and-bc-course-and-exam-description.pdf` | Fall 2020, file of June 2026 | `ap-calculus-ab-bc-course-and-exam-description-clarifications.pdf`: multiple choice 29 in 62 min and 13 in 38 min; wording of the Extreme Value Theorem (FUN-1.C.1) and FUN-7.B.2. No topic changed |
| Precalculus | `ap-precalculus-course-and-exam-description.pdf` | Fall 2026 | `ap-precalculus-ced-clarification-and-guidance.pdf`: 29 in 65 min, 13 questions in Part B, free response 35 min a part; wording of about 30 statements; open against closed intervals of increase is now an exclusion |
| Physics 1 | `ap-physics-1-course-and-exam-description.pdf` | Fall 2024, file of June 2026 | `ap-physics-1-course-and-exam-description-clarifications.pdf`: 42 questions in 85 min, free response 95 min. **No topic changed** |
| Chemistry | `ap-chemistry-course-and-exam-description.pdf` | Fall 2024 | none that touches content |
| Biology | `ap-biology-course-and-exam-description.pdf` | Fall 2025 | none that touches content |
| Environmental Science | `ap-environmental-science-course-and-exam-description.pdf` | Fall 2026 | `ap-environmental-science-course-and-exam-description-clarifications.pdf`: wording in 1.5, 1.6, 1.11, 2.6, 3.8, 4.3, 5.5, 5.7, 6.5; new names of the three free-response questions |
| Statistics | `ap-statistics-course-and-exam-description.pdf` | Fall 2026 (five units) | the edition itself |
| Macroeconomics | `ap-macroeconomics-course-and-exam-description.pdf` | Fall 2026 | clarification for spring 2027: "The phases of a business cycle are contraction and expansion" (was recession and expansion). The app's definition already says so |
| Microeconomics | `ap-microeconomics-course-and-exam-description.pdf` | Fall 2026 | none that touches content |
| CS Principles | `ap-computer-science-principles-course-and-exam-description.pdf`, `...-exam-reference-sheet.pdf` | Fall 2023; sheet © 2025 | none |

Also read: scoring guidelines `ap26-sg-` for Calculus AB and BC, Precalculus, Physics 1, Chemistry, Environmental Science
and Statistics, `ap25-sg-calculus-ab.pdf` and `-bc.pdf`; Chief Reader Reports `ap25-cr-report-` for Calculus, Precalculus,
Physics 1, Chemistry, Biology and Statistics, and `ap24-cr-report-statistics.pdf`; the Biology equation sheet (© 2025); the exam pages
`/courses/<course>/exam`. **Not readable**: the 2023 Calculus guide and report (they now sit behind AP Classroom),
`ap17-calculus-ab-q6.pdf` (gone), and the 2025 reports for both economics courses (not at the usual address).

## Exam layout, May 2027

The exam page and the CED's exam section agree with each other and with `content/exams/<id>/exam.yaml` and the
free-response lists for all eleven courses. No setting had to change.

| Course | Multiple choice | Free response | Calculator |
|---|---|---|---|
| Calculus AB, BC | 29 in 62 min, 13 in 38 min; 50% | 2 in 30 min, 4 in 60 min; 50% | none in I-A and II-B; graphing in I-B and II-A |
| Precalculus | 29 in 65, 13 in 40; 62.5% | 2 in 35, 2 in 35; 6 points each; 37.5% | the same pattern |
| Physics 1 | 42 in 85; 50% | 4 in 95 (10, 12, 10, 8 points); 50% | allowed throughout |
| Chemistry | 60 in 90; 50% | 3 long (10), 4 short (4) in 105; 50% | recommended throughout |
| Biology | 60 in 90; 50% | 2 long (9), 4 short (4) in 90; 50% | allowed throughout |
| Environmental Science | 80 in 90; 60% | 3 of 10 points in 70; 40% | allowed throughout |
| Statistics | 42 in 90; 50% | 4 of 10 points in 90; 50% | graphing, expected throughout |
| Macro, Micro | 60 in 70; 66% | 1 long (10), 2 short (5) in 60, 10 of them for reading; 33% | four-function allowed throughout |
| CS Principles | 57 + 5 with a passage + 8 select-two in 120; 70%; four options | Create task 30%, with 2 written-response questions (4 prompts) in 60 min | none named |

The unit weights in the CEDs also match the `shares`.

**Five choices in economics.** All 15 sample multiple-choice questions in each economics CED have choices A to E (Macroeconomics pp. 134 to 138,
Microeconomics pp. 126 to 132). The exam pages give no number, and the College Board's list of course changes
(https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview) records a cut from five to four for the two English
courses ("Fall 2024") and none for these two. The app's questions have four. Both practice tests now say so in their
intro, and the work stays open in `docs/gaps/apmacro.md` (G7) and `docs/gaps/apmicro.md` (G9). The samples of the other nine CEDs have four.

## Wrong in the app, and corrected

| What was wrong | What the document says | Correction |
|---|---|---|
| Chemistry, hard lesson `buffers_titrations`: the worked example computed the new pH of a buffer after HCl was added | CED p. 157 (8.9.A.1): "Computation of the change in pH resulting from the addition of an acid or a base to a buffer will not be assessed". Titrations of monoprotic acids are inside the course (p. 153) | New example: the pKa from one reading of a titration. A key point says what the exam asks about buffers instead |
| Chemistry, `rx_redox` asked for "the oxidizing agent" and "the reducing agent"; two cards taught the first | p. 84 (4.7.A.3): the meaning of both terms "will not be assessed" | The questions ask which species takes or gives electrons; the cards say what is oxidized and reduced |
| Chemistry, `th_concepts`: "Enthalpy is a state function. What does this imply ...?" | p. 121 (6.9.A.1): "The concept of state functions will not be assessed" | Asked as Hess's law: one step or several |
| Precalculus, `unit_circle_trig`: 27 questions, a key point and the skill's name on the laws of sines and cosines | They occur only in 4.8.D.2 (p. 117), and "Unit 4: Not assessed on the AP Exam" (pp. 16 and 169) | Taken out. In their place questions on the point (r cos θ, r sin θ) of a circle, 3.2.A and 3.3.A.1. The skill is now "The Unit Circle & Radians". The ACT keeps its triangle questions |
| Statistics, `stat_regression`: a card, the hard lesson and two families worked out the slope as r·(s_y/s_x) | 5.5.A.2 to 5.5.A.4 (p. 153): slope, intercept and r are "calculated using technology"; the formula sheet (p. 228) has only ŷ = a + bx | Both families and the lesson now use the point of means, which 5.5.A.1 keeps |
| Statistics, `cs_counts`: one table had an expected count of exactly 5.0 and was keyed as meeting the condition | see the next section | Replaced. A test keeps 5 out |
| Statistics, cards for intervals and chi-square left out the 10% condition | 3.3.B.1, 3.14.D.1, 4.2.C.1: three conditions each time | Added |

`tools/tests/test_course_scope.py` holds these exclusions, with those that were already respected.

## The open questions

- **Chi-square condition.** The CED says both: 3.14.D.1.iii (p. 111), "all expected counts should be greater than 5"; and the
  advice for the exam (p. 82), "Precise student answers state that all expected counts (rather than actual counts) are at
  least 5." The card keeps "at least 5", the wording given for students' answers, and no question depends on the difference.
- **Other conditions.** Random sample, or random assignment in an experiment; n at most 10% of the population when sampling without
  replacement, not needed in an experiment (3.12.C.1.ii); one proportion: at least 10 successes and 10 failures, observed for an
  interval (3.3.B.1.iii) and expected, np₀ and n(1 − p₀), for a test (3.5.C.1.iii); two proportions in a test: the four counts
  with the combined proportion (3.12.C.1.iii); means: the population is approximately normal, or n ≥ 30, or no strong skew or
  outliers (4.2.C.1.iii), for pairs counted in differences.
- **Wording that earns the points.** Write "random sample", not "SRS" or "random" (CED p. 81; reports of 2024 and 2025); say why each
  condition is met, with numbers; conclude about the alternative hypothesis with the parameter and the population, never "accept the null"
  (3.13.C.3 and p. 82).
- **Precalculus 2.1.** Sums are outside: "series are formally outside of the scope of this framework" (topic notes, p. 169). Recursive rules
  are not mentioned anywhere in the document; the statements give only the general terms from term 0 and from term k (p. 55). A sequence is "a function
  from the whole numbers to the real numbers". `precalc_sequences.py` was right.
- **Chemistry 2.7.** Confirmed (pp. 51 and 52): the eleven shapes, from linear to square planar, are listed; hybridization with d orbitals is not assessed, and with more than
  four pairs "students are only responsible for the shape".
- **Physics 1 for fall 2026.** Only numbers of questions and minutes changed.
- **Physics 1: g = 10 or 9.8?** Both, so our 339 questions (of 1,692) that say "Use g = 10 m/s²" stay as they are.
  - Course description, file of June 2026, boundary statement in 1.3 (p. 31): "For all situations in which a numerical quantity is required for g, the value
    g ≈ 10 m/s² will be used. However, students will not be penalized for correctly using ... g = 9.81 m/s² or g = 9.8 m/s²." Also 2.6.B.2 (p. 51): g ≈ 10 N/kg.
  - Its sample multiple-choice question 13 (p. 184, key D) asks for the tension that is "most nearly" 3mg for 3.0 kg: the choices are 4, 30, 60 and 90 N, so 10 gives the key exactly
    and 9.8 (88 N) leads to the same choice.
  - The table of information gives 9.8 m/s² and 9.8 N/kg, in the course description's appendix (p. 211) and on the sheet (© 2025, p. 1). The model answers for the
    experiment question use 9.8 (scoring guidelines 2025, p. 12, and 2026, p. 13), and the point for the number is given for a range (2025: 0.90 to 1.15 kg).
  - The fall 2026 clarifications say nothing about g.
  - The card of `motion_1d` and a note under the constants of our reference sheet now say so.
- **CS Principles reference sheet.** The pseudocode in `csp_*.py` and in the lessons is the sheet's: 1-based lists with an error that ends the program for a bad index;
  INSERT, APPEND, REMOVE and LENGTH as we use them; RANDOM(a, b) with both ends; MOD with the precedence of * and /; REPEAT UNTIL until the
  condition is true; RETURN leaves at once; a blocked robot stays where it is and the program ends. The sheet adds that DISPLAY prints a space after the value.

- **Other points on the writers' lists, all confirmed**: Physics 1: L = mvr for an object on a straight line depends on the reference point
  (6.3.A.2.ii), collisions in two dimensions only as far as setting up the equations (p. 84), total energy ½kA² (7.4.A.4.ii). Chemistry: 5.9 asks for the rate law when the
  first step is not the slow one; Q against K after a stress (7.10.A.1). Biology: operons as inducible or repressible systems (6.5.B), water potential in bars, chi-square
  with degrees of freedom. Environmental Science: birds and bats for wind (6.12), greenhouse gases (9.3) kept apart from ozone (9.1). Economics: constant-cost
  industries (3.7), "capital and financial account" (6.1), productivity from technology, physical and human capital (5.6).

## Not stated by the pages, though the app teaches it

- Biology: mark and recapture (`marked_fish`, and a screen in `bio_ecology`) is not in the CED. One of the two forms of the question explains the method; both can count
  as practice in judging an experiment. The words proto-oncogene and tumor suppressor gene are not in the framework either.
- Precalculus: interest compounded n times a year (`exponential`).
- Microeconomics: that a minimum wage can raise employment under a single employer follows from the model; the CED says only that floors work differently in a
  monopsony (POL-4.A.3, p. 102). "Fair-return price" is not its term.
- Statistics: "more than about 2 standard deviations is unusual".

## Topics in the course descriptions with no question in the app (for later)

Counted by searching the text of every question for the topic's words, so a topic asked in other words may have been missed.

| Course | Topics with none | Three questions or fewer |
|---|---|---|
| Calculus AB, BC | 5.2 Extreme Value Theorem; BC also 10.4 integral test and 9.7 slope of a polar curve (one free-response task) | 6.10 completing the square and long division; 8.10 and 8.12 volumes about other axes |
| Precalculus | 1.4 points of inflection and extrema of polynomials; 1.14, 2.5, 2.6 regression with technology; 3.5 frequency; 3.6 phase shift | 2.13 inequalities; 3.13 complex numbers in polar form |
| Physics 1 | 6.6 escape speed and energy of an orbit (now taught in a hard lesson) | 2.3 pairs of forces; 2.9 banked curve and conical pendulum |
| Chemistry | 4.4 physical against chemical change | 7.8 particle pictures of equilibrium |
| Biology | 7.12 origin of life | 5.5 environment and phenotype; 1.2 elements of life |
| Environmental Science | 2.6 adaptation; 8.15 pathogens by name | 8.14 pollution and health (asbestos, dysentery) |
| Statistics | 1.3, 1.4 tables and bar graphs of one categorical variable; 2.1 mosaic and segmented plots | 1.1 investigative questions |
| Macroeconomics | 2.4 why the CPI overstates inflation | |
| Microeconomics | 1.2 economic systems by name | 5.2 shifts in the demand for a factor |
| CS Principles | none found | |
