# Hard-tier lessons for AP Calculus AB, Calculus BC and Precalculus (hl-math, 27 December 2026)

Modules `tools/content_gen/hard_lessons_calc.py` (26 skills) and `hard_lessons_precalc.py` (15 skills), test
`tools/tests/test_hard_lessons_math.py`. The screens teach mathematics; what needed a source is what they say
about how the exam is scored, and which topics belong to the courses.

**None of the official pages below was opened.** apcentral.collegeboard.org is outside this session's network,
so every line is marked *search result only*: it was read on 27 December 2026 in the summary and quotations of a
web search restricted to College Board sites. The list of pages and points still to confirm is in the
coordinator's request for access.

## Claims in the screens

| Screen | Says | Source | Result |
|---|---|---|---|
| linearization_lhopital, plan | Free response: show the limits of top and bottom separately; do not write that the limit "= 0/0" | 2023 scoring guidelines (`ap23-sg-calculus-bc.pdf`; the first point is for two separate limits, and a limit set equal to 0/0 does not earn it), 2023 Chief Reader Report (`ap23-cr-report-calculus.pdf`) and the course description (0/0 labels a form, it is not a value in an equation) | search result only |
| mvt_extrema, plan | Told only that f is differentiable, say that it is therefore continuous | 2023 Chief Reader Report: students must argue that differentiability gives continuity, a condition of the theorem; 2017 commentary (`ap17-calculus-ab-q6.pdf`) says the same | search result only |
| mvt_extrema, third screen | Absolute extrema: deal with every candidate and both endpoints; values of f do that most simply | 2025 scoring guidelines (`ap25-sg-calculus-ab.pdf`, a global argument by evaluation or reasoning for each candidate and endpoint) and 2025 Chief Reader Report (`ap25-cr-report-calculus-ab-bc.pdf`, the candidates test is often the most straightforward way) | search result only. The draft said "give the value of f at every candidate"; cut down, since reasoning is accepted too |
| curve_analysis, plan | A sign chart alone is no reason | 2025 Chief Reader Report: sign charts help to organize thinking but do not by themselves justify; a 2005 report says the same | search result only |
| separable_equations, plan | Work that never separates the variables earns none of the points for solving | Scoring guidelines of 2008, 2013, 2023, 2024 and 2026 (0 of 6, 0 of 5, 0 of 4, 0 of 5, P5 to P9 not earned); the course description says that a failure to separate or a missing constant severely limits the points | search result only. How much a missing + C costs differs by year, so the screen does not say |
| power_series, plan | Test both endpoints and name the test used at each | 2025 scoring guidelines (`ap25-sg-calculus-bc.pdf`, Question 6: one point for considering both endpoints; naming an appropriate test is sufficient for the analysis) | search result only |
| related_rates, motion_rates | Interpretations and rates with units | Course description, Topic 4.1 and the derivative's units (units of f over units of x) | search result only |
| euler_logistic_arc, third screen | Carrying capacity as the limit; the size at which growth is fastest | Course description: limiting value, and the value of the quantity when it changes fastest, are BC content (Topic 7.9) | search result only; "half of L" is also proved in the test from the example's equation |
| series_convergence, power_series | Alternating series error bound, Lagrange error bound | Course at a glance: Topics 10.10 and 10.12, BC only | search result only |
| rates_of_change | Rate of change increasing means concave up | Precalculus course description, EK 1.1.B.3 and 1.3.B.3; 2026 scoring guidelines accept either wording | search result only |
| polynomials, third screen | The degree is the least n for which the nth differences are constant | Precalculus course description, EK 1.5.A.6 | search result only; n!·a is computed in the test |
| polar_functions | Average rate of change of r uses r with its sign | EK 3.15.A.4 and the clarification that changed "radius" to "signed radius" (`ap-precalculus-ced-clarification-and-guidance.pdf`) | search result only |
| unit_circle_trig, inverse_trig_equations | Angles in radians, exact values | Question 4 directions in the 2024 to 2026 papers: exact values where no calculator is needed, radians, real solutions | search result only |

## Practices the plans follow

Calculus: Implementing Mathematical Processes, Connecting Representations, Justification, Communication and
Notation; skill 3.C is to confirm that a theorem's hypotheses hold and 3.D to apply a definition, theorem or
test (course description, search result only). Precalculus: Procedural and Symbolic Fluency, Multiple
Representations, Communication and Reasoning (course at a glance, search result only).

## Taught although the course description does not ask for it

- `unit_circle_trig` keeps its law of cosines on the first screen, because the bank of this skill asks
  for it (`tf_triangle_laws`).

## Sequences: what Topic 2.1 asks (second round, 27 December 2026)

The course drew its `sequences` questions from the ACT's families: 15 of 40 hard questions asked for a sum and others for
a term of a recursive rule. `docs/gaps/apprecalc.md` lists sums and two-term recursive rules as outside the course; the
other recursive rules, which are neither arithmetic nor geometric, went with them. The skill now has its own families
and card (`tools/content_gen/precalc_sequences.py`); the ACT keeps its own.

| Used in the families and the card | Source | Result |
|---|---|---|
| A sequence is a function of whole numbers, and its graph is a set of separate points | Fiveable's guide to Topic 2.1 (whole numbers); Flipped Math words the learning objective with natural numbers | search result only, and the two differ. The questions say which n are meant, or name the terms, so neither reading changes a key |
| aₙ = aₖ + d(n − k), and the same from any term of a geometric sequence | UWorld's study document for 2.1 (`PRECAL-2.1-First-Edition.pdf`) | search result only; an identity, and the test checks it |
| Equal differences mean arithmetic, equal ratios mean geometric | Fiveable and Varsity Tutors pages on 2.1 | search result only; a definition |

The College Board's own text of Topic 2.1 was not found in a search result. Its clarification document changes
2.1.B.3; the new wording was not seen.

## Real-world claims

None that needs a source. The tanks, soup, drone, vine, garage and drug are invented, and nothing is
stated about real ones. Speeds, sizes and prices were chosen to be possible (a drone descending at 5 m/s, soup at
90°C).

## Numbers

Every number in the 82 worked examples is worked out again in the test from the example's own givens, by numerical
derivatives and integrals, sign changes, differential equations or counting, and the test fails if any number in
an example is not covered. A second test changes one given at a time and requires the check to fail. Thirty-odd
formulas and numbers in the bodies and key points are checked as well.

## Problems in existing content

- `teaching_ap.py`, curve_analysis: "Optimisation ... optimise" is now "Optimization ... optimize".
- "1eˣ", "+ −5x·eˣ", "1 liters per hour", "r = 1sec θ", "1√2", "the 23th term", "after 1 years", "How many
  subscribers to a newsletter will there be": fixed in the generators in the second round, with the same slips in
  the other modules. `tools/audit/text_faults.py` counts them, and `tools/tests/test_text_faults.py` fails when a
  family makes one.
