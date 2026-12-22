# Hard questions of several steps: Chemistry, Biology, Physics 1, Environmental Science

Code: `tools/content_gen/hard_science.py`. Tests: `tools/tests/test_hard_science.py`.

| Exam | Families | Questions |
|---|---|---|
| apchem | 56 | 64 |
| apbio | 51 | 58 |
| apphysics1 | 58 | 60 |
| apes | 50 | 50 |

Every skill of the four courses has at least three. All are at the hard tier with the tag and subskill `multistep`.

## Facts checked

Pages were read in December 2026 through a reader that summarizes them, not as full text. Wikipedia unless another
source is named. CED is the official course and exam description.

| Claim | Page | Result |
|---|---|---|
| First five ionization energies of Na, Mg, Al, K, Ca, rounded to 10 kJ/mol | Molar ionization energies of the elements | confirmed |
| Standard potentials of Cu, Pb, Ni, Co, Cd, Fe, Zn, Mn (rounded) | Standard electrode potential (data page) | confirmed |
| Ranges of methyl orange, methyl red, bromothymol blue, phenolphthalein, alizarin yellow R | PH indicator | confirmed |
| Enthalpies of formation of CO₂, H₂O(l), CH₄, C₂H₆, C₃H₈, C₂H₄, C₂H₂, CH₃OH(l), C₂H₅OH(l) | Standard enthalpy of formation | confirmed |
| Neutralization of strong acid by strong base, about −57.6 kJ/mol (the temperature rises in the question agree) | Enthalpy of neutralization | confirmed |
| A blocker of the H⁺ channel of ATP synthase slows electron flow | Oligomycin | confirmed; that an uncoupler restores oxygen use is not on the page and rests on the mechanism |
| DNP lets H⁺ leak back and turns the gradient into heat | 2,4-Dinitrophenol | confirmed; the rise in oxygen use is only implied there |
| A weed killer blocks electron flow after photosystem II | DCMU | confirmed |
| Cholera toxin locks the G protein on; cyclic AMP rises; salt and water are lost | Cholera toxin | confirmed |
| A drug blocks transport from the ER to the Golgi | Brefeldin A | confirmed; the drug is not named |
| Cystic fibrosis is autosomal recessive | Cystic fibrosis | confirmed |
| Red–green color blindness is X-linked recessive | Congenital red–green color blindness | confirmed |
| Water lost by furrow, flood, spray and drip irrigation | Environmental Science CED, 5.5 | confirmed |
| Drawbacks of pest management, fish farming, nuclear, wind and water power, compost, incineration, HFCs | same CED | confirmed |
| Salt builds up under drip irrigation | Drip irrigation | confirmed |
| No-till farming: less erosion, more herbicide | No-till farming | confirmed |
| Insects have become resistant to Bt corn | Genetically modified maize | confirmed |
| Permeable paving clogs | Permeable paving | confirmed |
| Net pens: waste, disease, escapes | Aquaculture of salmonids | confirmed |
| Desalination brine is dense and harms life on the seafloor | Seawater desalination | confirmed |
| Dams trap sediment, starve the river below, release cold water | Environmental impact of reservoirs | confirmed |
| Clearing land for biofuel crops can release more carbon than the fuel saves for years | Indirect land use change impacts of biofuels | confirmed; estimates vary widely, so no number is given |
| Limestone scrubbers make calcium sulfite and give off CO₂ | Flue-gas desulfurization | confirmed |
| What a three-way catalytic converter does; it must be hot | Catalytic converter | confirmed |
| Electrostatic precipitators act on particles | Electrostatic precipitator | confirmed; the page does not discuss gases |
| Ultraviolet treatment leaves nothing in the water to protect it later | Ultraviolet germicidal irradiation | confirmed |
| Incineration cuts volume and leaves toxic fly ash | Waste-to-energy | confirmed |
| HFCs spare the ozone layer and warm the climate; agreement of 2016 to cut them | Hydrofluorocarbon | confirmed |
| An animal brought in to eat pests became a pest itself | Biological pest control | confirmed (cane toad, not named) |
| Tree plantations of one species hold less wildlife | Tree plantation | confirmed; a claim that native trees store carbon as well was cut; the spread of one pest is general reasoning |
| Methane over 100 years: 30 times CO₂ (fossil methane) | Global warming potential | confirmed |
| 7.8 billion t of CO₂ for 1 ppm; about half of emissions stay in the air | Carbon dioxide in Earth's atmosphere | confirmed |
| About 360 billion t of water for 1 mm of sea level | Sea level rise | worked out from a figure on the page (3,902 Gt for 10.8 mm) |
| Floating ice hardly changes sea level | Sea level rise | confirmed |
| Rising air cools about 10°C/km when dry and 5 to 6°C/km in cloud | Lapse rate | confirmed (9.8 and about 5) |
| Topsoil is about 1.3 g/cm³ | Bulk density | confirmed (1.0 to 1.6) |
| Losing 90% of an area halves its species | Species–area relationship | not confirmed; now a figure given in the question for one invented region |
| Organic waste uses up oxygen; warm water holds less | Water pollution | confirmed |

Everything else is invented and does not claim to be real. Constants such as energy per kilogram of coal are given in the question.

Course limits were checked in the four CEDs, read in parts. The sheet of formulas for Biology was cut off and not seen.

## How it was checked

* Keys: the tests work out the answer again from the printed question for more than 94% of the questions, by code separate from the generator.
  Nine questions come from hand-written sets whose key is not recomputed: six `tradeoff` and one each of `mend_the_study`,
  `second_change` and `cyclin_mutants`.
* 300 draws of every family without an error. Over those draws the right answer is the longest option 19 to 23% of the time and the shortest 22 to 26%.
* One generated question set was read from start to end by its author. That led to changes in about twenty families: impossible
  percents (above 100) as wrong answers, a subtraction that was off by 0.01, missing commas in thousands, and notes repeated for two options.

## Limits

* No second person or blind reader has answered these questions.
* The new graphs (`bond_wells`, `speed_squared_line`, `kinetic_energy_graph`) were not looked at in the app.
* In some questions two wrong options still share a note, where the same reason rules out both.
* The last choice of wrong answers in some numeric families is a multiple of the key with a general hint. It is used when the named slips
  land too close to one another or on the wrong side.
* `tools/audit/automated_checks.py` reads `assets/content`, so it has not covered these questions.
* A few families have few distinct prompts and are registered for one question on purpose.
