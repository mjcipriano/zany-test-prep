# Hard-tier lessons for the sciences: what was read and checked

27 December 2026. Code: `tools/content_gen/hard_lessons_physics.py`, `hard_lessons_chem.py`, `hard_lessons_bio.py`,
`hard_lessons_env.py`. Test: `tools/tests/test_hard_lessons_science.py`.

The lines about the course descriptions were first written from search results and earlier reports. The PDFs were read later the same day: "read:"
gives the printed page. Editions and the corrections that followed are in `v320-verify-ap.md`.

## What the exams ask and grade

| Point | Where from | Used in |
|---|---|---|
| Physics 1: naming a law ("conservation of energy") is not a complete answer | read: CED p. 103 | `rotational_energy`, a key point |
| Physics 1: multiple choice asks for functional dependence and claims; g ≈ 10 | read: CED pp. 31 (g = 10 m/s²; 9.8 and 9.81 accepted) and 172 (functional dependence 10 to 15%, claims 20 to 25%) | the "To keep ... the same" points; g = 10 m/s² |
| Physics 1: a satellite escapes when the mechanical energy of the system is zero (6.6.A.3) | read: CED p. 117, 6.6.A.3 | `angular_momentum_orbits`, third screen |
| Physics 1: banked curves without friction are in topic 2.9 | read: CED p. 58 (with friction only in words) | `circular_gravity`, third screen |
| Physics 1: some answers left out the principle that starts a derivation, or took a force for its torque | read: Chief Reader Report 2025, Questions 1 and 3 | "write every equation before you put any of them together" |
| Chemistry: a point can require the right number of significant figures; readers want work shown with units | read: guide 2026, p. 2 (Point 04); report 2025, pp. 18, 29 and 34 | `solutions_spectroscopy`; units in every worked example |
| Chemistry: M₁V₁ = M₂V₂ used where a mole ratio is needed is a common error | read: report 2025, p. 13 | `reaction_types` |
| Chemistry: with more than four pairs only the shape is asked; d-orbital hybrids are not assessed; the seesaw, T-shaped, square planar and other shapes are listed (2.7) | read: CED pp. 51 and 52 | `lewis_vsepr`, third screen |
| Chemistry: a cell farther from equilibrium has a larger voltage, zero at Q = K; Le Châtelier's principle does not apply to a working cell (9.10) | read: CED p. 176, 9.10.A.1 to 9.10.A.3 | `electrochemistry`, third screen |
| Biology: a control group is often confused with controlled variables | read: report 2025, p. 11 | `bio_enzymes`, third screen |
| Biology: Ψ = Ψp + Ψs, Ψs = −iCRT, p² + 2pq + q² = 1 are on the formula sheet | read: equation sheet © 2025, pp. 1 and 2 (R = 0.0831 L·bar/(mol·K); 7.81 for 3 degrees of freedom at 0.05) | `bio_membranes`, `bio_evolution` |
| Environmental Science: seven practices, among them Mathematical Routines and Environmental Solutions; question 1 designs an investigation | read: CED p. 225; exam page | `env_data`, third screen; the drawback screen of `env_energy` |
| Environmental Science: setup and answer are separate points in calculations | read: guide 2026, pp. 8 and 9 (three calculations, two points each) | `env_energy`, a key point |
| Environmental Science: rule of 70; furrow irrigation loses about 1/3 of the water, spray 1/4 or less, drip about 5% (5.5) | read: CED p. 72 (3.8) and pp. 99, 100 (5.5; flood irrigation loses about 20%) | `env_populations`, `env_agriculture` |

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
| Drip lines and salt; no-till and herbicide; dams, nuclear and wind | `hard-sci.md`; Environmental Science CED p. 132 (6.12) for birds and bats, read | confirmed |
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
