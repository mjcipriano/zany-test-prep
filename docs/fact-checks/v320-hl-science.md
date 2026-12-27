# Hard-tier lessons for the sciences: what was read and checked

27 December 2026. Code: `tools/content_gen/hard_lessons_physics.py`, `hard_lessons_chem.py`, `hard_lessons_bio.py`,
`hard_lessons_env.py`. Test: `tools/tests/test_hard_lessons_science.py`.

`apcentral.collegeboard.org` could not be opened in this session. Lines about the course descriptions rest on what a web
search returned from those pages ("search result only"), or on a report in this repository whose author did read them
("from the gap report", `docs/gaps/`; "from frq-science", `docs/fact-checks/frq-science.md`). They should be confirmed
when the pages can be opened.

## What the exams ask and grade

| Point | Where from | Used in |
|---|---|---|
| Physics 1: naming a law ("conservation of energy") is not a complete answer | [CED](https://apcentral.collegeboard.org/media/pdf/ap-physics-1-course-and-exam-description.pdf), search result only | `rotational_energy`, a key point |
| Physics 1: multiple choice asks for functional dependence and claims; g ≈ 10 | from the gap report (`apphysics1.md`, G1) | the "To keep ... the same" points; g = 10 m/s² |
| Physics 1: a satellite escapes when the mechanical energy of the system is zero (6.6.A.3) | same CED, search result only | `angular_momentum_orbits`, third screen |
| Physics 1: banked curves without friction are in topic 2.9 | from the gap report (G5) | `circular_gravity`, third screen |
| Physics 1: some answers left out the principle that starts a derivation, or took a force for its torque | [Chief Reader Report 2025](https://apcentral.collegeboard.org/media/pdf/ap25-cr-report-physics-1.pdf), search result only | "write every equation before you put any of them together" |
| Chemistry: a point can require the right number of significant figures; readers want work shown with units | [2026 scoring guide](https://apcentral.collegeboard.org/media/pdf/ap26-sg-chemistry.pdf), [Chief Reader Report 2025](https://apcentral.collegeboard.org/media/pdf/ap25-cr-report-chemistry.pdf), search result only | `solutions_spectroscopy`; units in every worked example |
| Chemistry: M₁V₁ = M₂V₂ used where a mole ratio is needed is a common error | same report, search result only | `reaction_types` |
| Chemistry: with more than four pairs only the shape is asked; d-orbital hybrids are not assessed; the seesaw, T-shaped, square planar and other shapes are listed (2.7) | [CED, Fall 2024](https://apcentral.collegeboard.org/media/pdf/ap-chemistry-course-and-exam-description-effective-fall-2024.pdf), search result only | `lewis_vsepr`, third screen |
| Chemistry: a cell farther from equilibrium has a larger voltage, zero at Q = K; Le Châtelier's principle does not apply to a working cell (9.10) | same CED, search result only | `electrochemistry`, third screen |
| Biology: a control group is often confused with controlled variables | [Chief Reader Report 2025](https://apcentral.collegeboard.org/media/pdf/ap25-cr-report-biology.pdf), search result only | `bio_enzymes`, third screen |
| Biology: Ψ = Ψp + Ψs, Ψs = −iCRT, p² + 2pq + q² = 1 are on the formula sheet | [sheet](https://apcentral.collegeboard.org/media/pdf/ap-biology-equations-and-formulas-sheet.pdf), search result only | `bio_membranes`, `bio_evolution` |
| Environmental Science: seven practices, among them Mathematical Routines and Environmental Solutions; question 1 designs an investigation | [course page](https://apcentral.collegeboard.org/courses/ap-environmental-science), search result only | `env_data`, third screen; the drawback screen of `env_energy` |
| Environmental Science: setup and answer are separate points in calculations | from frq-science (2026 paper and guide) | `env_energy`, a key point |
| Environmental Science: rule of 70; furrow irrigation loses about 1/3 of the water, spray 1/4 or less, drip about 5% (5.5) | [CED](https://apcentral.collegeboard.org/media/pdf/ap-environmental-science-course-and-exam-description.pdf), search result only; also in `hard-sci.md` | `env_populations`, `env_agriculture` |

## Claims about the real world

"S:" is a page seen through the search tool, not opened.

| Claim | Source | Result |
|---|---|---|
| Ionization energies of aluminum 580, 1,820, 2,740, 11,580 kJ/mol | `hard-sci.md` | confirmed there |
| ΔH°f of C₃H₈, CO₂, H₂O(l) | `hard-sci.md`; the same values as in the questions | confirmed there |
| SF₄ is a seesaw with one lone pair, and polar | S: Wikipedia, Seesaw molecular geometry; University of Houston course page | confirmed |
| 2NO + O₂ → 2NO₂ through N₂O₂ in a fast equilibrium gives k[NO]²[O₂]; other mechanisms give the same law | S: MIT OpenCourseWare 5.111, lecture 32/33 | confirmed. The notes define the rate with a factor of 2, which goes into k |
| A lac repressor that cannot bind lactose keeps the genes off, also beside a normal repressor | S: LibreTexts, *Online Open Genetics* 12.2; Pierce, *Genetics Essentials* | confirmed |
| One mutant copy of a proto-oncogene is enough; for tumor suppressors both copies as a rule | S: Lodish, *Molecular Cell Biology* 24; Wikipedia, Two-hit hypothesis | confirmed; "as a rule" added because there are exceptions (haploinsufficiency) |
| A cell cannot finish mitosis if the cyclin is not broken down | S: PMC5084644, PMC4128882 | confirmed; the stage at which it stops depends on the cell, so none is named |
| Mating among near neighbors gives fewer heterozygotes than expected | S: Wikipedia, Wahlund effect | confirmed in general; the snails are invented |
| Oxygen use falls when ATP synthase is blocked and rises when H⁺ leaks | `hard-sci.md` | as there |
| Drip lines and salt; no-till and herbicide; dams, nuclear and wind | `hard-sci.md`; 2012 scoring guide for Environmental Science (search result only) for birds and bats | confirmed |
| 1 mm of sea level, methane at 30 times CO₂, half of CO₂ stays in the air | `hard-sci.md` | as there |

Everything else is invented (islands, lakes, towns, fish stocks, compounds M, X, Q) or is standard course content that was
worked out, not looked up.

## How the numbers were checked

The test solves each of the 60 worked examples again from its givens, by another route where there is one (small time steps
for the elevator, the cliff, the box and the spring; a search over all values for forces, masses and hours; a search over
all orders for the mold; a simulation of the fishery). Every number printed in a step must be a given or one of those
results, to the last digit shown. The 170 or so sums in the text are also evaluated as printed. When each printed number was
changed by one in its last digit, 89% of the 1,078 changes were caught; the rest were labels, coefficients in symbolic
equations such as 30 = 5a, or digits that happen to be another number of the same problem. Those lines were read by hand.
