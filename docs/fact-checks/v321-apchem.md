# AP Chemistry by topic, and a full reading of the course: what was read and checked

28 December 2026. Code: `tools/content_gen/chem_gen.py`, `ap_data_chem.py`, `topics_apchem.py`, `topics_apchem_sets.py`; the Chemistry parts of
`hard_science.py`, `frq_science.py`, `hard_lessons_chem.py` and `teaching_ap.py`. Tests: `tools/tests/test_chem_families.py`,
`test_topics_apchem.py`, `test_hard_science.py`, `test_ap_data.py`. The topics are in `content/coverage/apchem.json`; what each piece rests on is in
`content/reviews/log/apchem.jsonl`.

**CED** is the *AP Chemistry Course and Exam Description*, effective Fall 2024
(https://apcentral.collegeboard.org/media/pdf/ap-chemistry-course-and-exam-description-effective-fall-2024.pdf), units 1 to 9 read as extracted text.
**W:** is the English Wikipedia article of that title, read as source text. **S:** is the summary of a web search; the pages were not opened.

## Wrong keys and options that were also right

| Where | What was wrong | Checked against | Now |
|---|---|---|---|
| `gs_solubility`, medium | Ethanol, methanol and acetic acid were offered as *not* soluble in hexane | W: Ethanol ("also miscible with light aliphatic hydrocarbons, such as pentane and hexane") | only salts and sugars stand beside the right answer |
| `at_trends` | K and Rb were ranked by electronegativity, but both are 0.82 | W: Electronegativities of the elements (data page) | Cs (0.79) in place of Rb |
| `im_identify`, easy | asked for the "strongest" force in HCl, where dispersion may outweigh the dipole | the CED asks for the forces that act | asks which forces act |
| `eq_solubility`, medium | HCl was added to AgCl, which also adds a common ion | worked out | dilute nitric acid |
| `eq_ksp`, medium and hard | real salts with invented solubilities | – | invented salts |
| `te_electrolysis` | Al³⁺ was reduced to metal from a water solution | potentials: Al³⁺ −1.66 V, water −0.83 V | from a molten salt |
| `rx_precipitate` | needed solubility rules that the exam does not ask for | CED 4.7: only Na⁺, K⁺, NH₄⁺, NO₃⁻ salts | answerable with that rule |
| `ab_weak` | an acid 10% ionized was solved with the approximation | worked out | that case is gone |

## Tables of real values

| Values | Source | Result |
|---|---|---|
| Electronegativities (Pauling) for bond polarity and trends | W: Electronegativities of the elements (data page) | confirmed |
| First ionization energies | W: Molar ionization energies of the elements | confirmed |
| Metallic radii: Fe 126, Ni 124, Cu and Cr 128, Zn 134, Ag and Au 144, Al 143, Mg 160, Pt 138.5, Ti 147, Na 186, K 227 pm; covalent radii: C 76, N 71, B 84, H 31 pm (`alloys`) | W: Metallic radius, Covalent radius, Atomic radii of the elements (data page) | confirmed |
| Boiling points in `im_rank`, `im_boiling`, and melting points in `bs_lattice` | the W article of each compound (about 45 opened) | confirmed; CO₂, which sublimes, was taken out of a boiling-point series |
| Lattice energies: LiF 1030, NaCl 786, NaBr 747, NaI 704, MgO 3795, CaO 3414 and others | W: Lattice energy | confirmed for the compounds on the page |
| Bond energies | S: a table of average bond enthalpies; published tables differ by 1 to 10 kJ/mol | near enough; every question prints its values |
| Enthalpies of formation, C₂H₆ −84, C₃H₈ −105, and of combustion | W: Standard enthalpy of formation, Heat of combustion | corrected to these values |
| Standard electrode potentials | W: Standard electrode potential (data page); `content/reference/` | confirmed |
| pKw at 10, 20, 25, 30, 40, 50°C: 14.535, 14.167, 13.997, 13.830, 13.535, 13.262 (`neutral_water`) | W: Self-ionization of water | confirmed |
| pKa of haloacetic acids: ClCH₂COOH 2.86, FCH₂COOH 2.6, CHF₂COOH 1.33, CF₃COOH below 1 (`ab_strength`) | W: the article of each acid | the order is confirmed; no value is printed |
| Ranges and colors of indicators | W: PH indicator | confirmed |
| Ksp of AgCl, AgI, BaSO₄, CaCO₃, CaSO₄, CuS (`eq_solubility`, easy) | W: the article of each salt | confirmed; AgBr (5.0 against 5.4 × 10⁻¹³) and PbSO₄ (2.5 against 2.1 × 10⁻⁸) differ a little, and only their order matters. ZnS was not found and was taken out |
| Specific heats of lead, silver, copper, iron, aluminum (`th_heat`) | W: Table of specific heat capacities | confirmed |
| Heats of fusion and vaporization of water, ammonia, ethanol, benzene at the boiling point (`th_phase`) | W: Enthalpy of vaporization, Enthalpy of fusion, and the data pages | confirmed (ethanol 38.6 kJ/mol at its boiling point) |
| pKa: HF 3.2, CH₃COOH 4.8, H₂PO₄⁻ 7.2 (`ab_buffer`) | W: Hydrogen fluoride, Acetic acid, Phosphoric acid | confirmed; NH₄⁺ 9.2 and HCO₃⁻ 10.3 from memory |
| Which reactions are endothermic (`eq_lechatelier`) | worked out from W: Standard enthalpy of formation | confirmed |

## Real facts in the hand-written sets

Liquids, gases and salts without a name are invented, and so are the student data.

| Claim (set) | Source | Result |
|---|---|---|
| Enthalpies of solution: NH₄NO₃ +25.69, NaCl +3.87, NaOH −44.50, KOH −57.61 kJ/mol (`five-grams-of-each`) | W: Enthalpy change of solution | the four final temperatures are worked out from these, for a cup that loses no heat |
| Boiling points of pentane 36, hexane 69, octane 126°C (`distilling-three-liquids`) | W: Pentane, Hexane, Octane | confirmed |
| CuSO₄·5H₂O is blue, loses water on heating and turns white (`four-observations`) | W: Copper(II) sulfate | confirmed |
| PbI₂ is bright yellow, AgCl white; iodine gives a violet vapor | W: Lead(II) iodide, Silver chloride, Iodine | confirmed |
| I⁻ and MnO₂ speed up the breakdown of H₂O₂ and are catalysts (`iodide-and-peroxide`, `weighing-the-catalyst`) | W: Elephant's toothpaste, Hydrogen peroxide | confirmed; the two steps are called a proposed mechanism |
| Ammonia on iron: gases stick, bonds break, atoms join, NH₃ leaves; sulfur compounds block the surface (`iron-surface`) | W: Haber process, Catalysis | confirmed |
| Water ordered around small, highly charged ions can lower the total entropy (`four-salts-dissolving`) | CED 9.6; W: Solvation | confirmed |
| Steel is an interstitial alloy, brass a substitutional one; an alloy conducts (`alloys`) | CED 2.4; W: Alloy, Steel | confirmed |
| Glass is an amorphous solid (`glass-is-amorphous`) | W: Glass | confirmed |
| Proposed mechanisms 2NO ⇌ N₂O₂, then O₂ or H₂; NO + Br₂ ⇌ NOBr₂, then NO (`fast_equilibrium`) | W: Dinitrogen dioxide, Nitrosyl bromide (third order), Rate-determining step (pre-equilibrium) | the method and the first equation are on the pages; the mechanisms are called proposed |
| ΔG°f of liquid water −237 kJ/mol; vaporization +44 at 25°C; O–H bonds broken in H₂O(g) +242 kJ/mol | W: Standard enthalpy of formation for the last two; the first from memory | the last two follow from −285.8 and −241.8 |

## Written from memory, and what was looked up since

NO has to strike O₃ with its nitrogen end (`orientation-of-a-collision`); why metal feels colder than wood; how a rechargeable battery is
charged; the colors of the four lines in `photons`. They are standard teaching. The blind reader looked up the first three afterwards: for NO and O₃ a search (textbooks say that the N atom must strike; a beam study of 1984 found that some sideways approaches react as well), W: Thermal effusivity, W: Rechargeable battery. The colors in `photons` are still from memory.

## What the course leaves out

No question names an oxidizing or reducing agent, asks for d-orbital hybrids (sp³d is only ever a wrong option), uses molality, colligative properties, phase diagrams,
the Arrhenius equation in numbers, the new pH of a buffer after acid is added, or a conversion between Kc and Kp. These are exclusion statements of the CED.
