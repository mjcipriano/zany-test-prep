# Typed answers (student-produced responses) on the SAT suite

Written 27 December 2026 from search results; every point was then checked the same day on the
official pages, which had become reachable. Sources, all read 27 December 2026:

- **DIR**: Bluebook Test Directions in English, Fall 2026, one paper for each test:
  [SAT School Day](https://satsuite.collegeboard.org/media/pdf/english-sat-test-directions-bb.pdf),
  [PSAT/NMSQT](https://satsuite.collegeboard.org/media/pdf/english-pn-test-directions-bb.pdf),
  [PSAT 8/9](https://satsuite.collegeboard.org/media/pdf/english-psat89-test-directions-bb.pdf).
  The Math directions, compared by program, are word for word the same in all three.
- **AF**: [Assessment Framework](https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf),
  version 4, September 2026.
- **SPR**: the [Student-Produced Responses page](https://satsuite.collegeboard.org/sat/whats-on-the-test/math/student-produced).
- **PT**: the official practice tests, answer explanations (only for how answers are entered).

## How many, and where

| Point | Source |
|---|---|
| Of the 40 scored Math questions, 28-32 have four options and 8-12 are typed (about 25%), on all the tests | AF Tables 7, 15, 19, 20; SPR |
| Typed, in the order Algebra, Advanced Math, Problem-Solving and Data Analysis, Geometry (and Trigonometry): SAT 3-4, 3-4, 1-2, 1-2; PSAT/NMSQT and PSAT 10 3-4, 2-3, 2-3, 1-2; PSAT 8/9 2-3, 2-3, 3-4, 1-2 | AF Table 20 |
| Each Math module: 22 questions, 20 scored and 2 pretest, 35 minutes. Each Reading and Writing module: 27, 25 and 2, 32 minutes. 98 questions in 2 hours 14 minutes | AF Tables 7, 8, 15 |
| Domain shares. Math: SAT 35, 35, 15, 15; PSAT/NMSQT 35, 32.5, 20, 12.5; PSAT 8/9 42.5, 20, 25, 12.5. Reading and Writing, all tests: Information and Ideas 26, Craft and Structure 28, Expression of Ideas 20, Conventions 26 | AF Tables 10, 16 to 19 |
| Math runs from easiest to hardest across each module. Reading and Writing goes by domain (Craft and Structure, Information and Ideas, Conventions, Expression of Ideas), and inside it by skill, then from easiest to hardest; Conventions from easiest to hardest whatever the skill | AF 3.1.1, Table 9, 4.1.1 |
| How typed questions are divided between the two modules, or placed inside one | the pages do not say |

**In the app.** 11 of 44 Math questions are typed: 5 in module 1 and 6 in module 2, on both routes (the
split is the app's choice). By domain, SAT and PSAT/NMSQT 4, 3, 2, 2; PSAT 8/9 3, 2, 4, 2: inside the
official ranges. **Changed after reading:** Reading and Writing modules ran from easy to hard as a whole;
they now go by domain and skill as on the test (`order` in `exam.yaml`). The order of the skills inside a
domain follows Table 10 and the official practice tests (transitions before the notes).

## What can be typed

| Rule | Source | In the app |
|---|---|---|
| Up to 5 characters for a positive answer, up to 6 with the minus sign for a negative one | DIR | every key has an exact form that fits; a longer entry is graded, with a note that gives a form that fits |
| A fraction that does not fit: "enter the decimal equivalent" | DIR | graded as a decimal; the note gives it |
| A decimal that does not fit: "truncating or rounding at the fourth digit" | DIR | the same |
| 2/3: 2/3, .6666, .6667, 0.666, 0.667 get credit; 0.66, .66, 0.67, .67 do not | DIR, table of examples | the same; the feedback says that it is rounded too early |
| −1/3: −1/3, −.3333, −0.333 get credit; −.33, −0.33 do not | DIR | the same |
| 3.5: 3.5, 3.50, 7/2 get credit; 31/2 and 3 1/2 do not. A mixed number is entered as an improper fraction or a decimal | DIR | a mixed number is not graded; the note says what to type. **Changed:** the note said that the test "reads 3 1/2 as 31/2"; no official page says so, and it now says that 3 1/2 gets no credit |
| "Don't enter symbols such as a percent sign, comma, or dollar sign" | DIR | ignored, with a note. 50% is read as 50, not as 0.5 |
| "If you find more than one correct answer, enter only one answer" | DIR; AF 4.1.6 | any of them is right; "5, 6" is not graded |
| Bluebook stops "entry of too many digits" and "nonnumerical characters other than the negative sign and the slash" | AF, chapter 2 (universal design, on error) | units and words are not graded; the note says to type the number only |
| Doubled slashes or points are cleaned before scoring | AF 2.2.8.1 | not copied |
| An equal fraction not in lowest terms (14/4 for 7/2) | the pages do not say; nothing asks for lowest terms, and PT calls its forms "examples of ways to enter" an answer | right |
| ".666" for 2/3: three digits with room for a fourth | on neither list; by the rule ("at the fourth digit") it stops too early | marked wrong |

The ACT has no typed answers: its Math questions have four options
([Research Report R2519](https://www.act.org/content/dam/act/unsecured/documents/R2519-Design-Framework-for-the-ACT-Enhancements-2026-02.pdf),
February 2026).

## Questions

The questions state no facts about the real world. Settings (a museum's visitors, a sample of
bakery customers) are invented. No question was copied from a practice test.
