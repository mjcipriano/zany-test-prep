# AP Biology by topic, and a full reading of the course: what was read and checked

28 December 2026. Code: `tools/content_gen/topics_apbio.py`, `bio_gen.py`, `ap_data_bio.py`; the Biology parts of
`wrong_concepts.py`. Tests: `tools/tests/test_topics_apbio.py`. The list of topics is `content/coverage/apbio.json`; what each
piece rests on is in `content/reviews/log/apbio.jsonl`.

**CED** is the *AP Biology Course and Exam Description*, V.1, effective Fall 2025
(https://apcentral.collegeboard.org/media/pdf/ap-biology-course-and-exam-description.pdf), read as extracted text, units 1 to 8 whole, with the
page on Section I. Numbers such as 5.1.A.2 are its essential knowledge statements. **W:** is the English Wikipedia article of that title, read as
source text. **S:** is the summary of a web search; the pages were not opened.

## The exam

| Point | Where | Used in |
|---|---|---|
| 60 questions in 90 minutes, single or "in sets of typically 4–5 questions" | CED p. 201 (Section I) | the practice test opens with four sets of three; its introduction says that the real sets are larger |
| Weights of the units: 8–11, 10–13, 12–16, 10–15, 8–11, 12–16, 13–20, 10–15% | CED, unit openers | shares unchanged |
| Outside the exam: structures of specific molecules, steps and enzymes of glycolysis, Krebs and Calvin cycle, full names of carriers, the equation for Gibbs energy, cyclin–CDK pairs, the genetic code by heart, disorders by name, mechanisms of behavior | exclusion statements, 1.4 to 8.1 | "rubisco" was taken out of the table of terms; the new questions name none of these |

## Real facts in the new questions

All studies, counts and species without a name are invented.

| Claim (set or family) | Source | Result |
|---|---|---|
| Elements of the four classes; phosphorus in nucleic acids and phospholipids, sulfur in proteins (`four-cell-samples`, `gain-of-a-seedling`) | CED 1.2.A.1, 1.7.A.2 | confirmed. The percents were worked out from formulas: starch C₆H₁₀O₅, tristearin C₅₇H₁₁₀O₆, an average nucleotide; a protein of average composition |
| Melting points of 18-carbon fatty acids with 0, 1, 2, 3 double bonds: 69, 13, −5, −11°C (`cold-water-tails`) | W: Stearic acid (69.3), Oleic acid (13 to 14), Linoleic acid (−12, −6.9 and −5 in three handbooks), α-Linolenic acid (−11) | confirmed; for linoleic acid one of three values |
| Double bonds kink the chain; more of them, more liquid | CED 1.5.A.1 | confirmed |
| Glycogen branches every 8 to 12 units and stores energy in animals (`chains-and-branches`) | W: Glycogen | confirmed |
| Fused cells: labeled proteins of the two mix, more slowly in the cold (`fused-cells`) | W: Fluid mosaic model (Frye–Edidin experiment) | confirmed; our numbers are invented |
| Lysosomes work at about pH 4.5 to 5.0, the cytosol is at 7.2 (`enzymes-out-of-place`) | W: Lysosome | confirmed |
| Mitochondria: circular DNA, division in two, small ribosomes; related to one group of bacteria; an antibiotic that stops bacterial ribosomes also harms them (`a-cell-within-a-cell`) | W: Symbiogenesis, Mitochondrial ribosome (55S in mammals), Chloramphenicol | confirmed; the drug is not named |
| Splitting ATP releases about 30 kJ/mol (`paying_with_atp`); burning a mole of glucose 2,805 kJ (`one-fuel-two-ways`) | W: Adenosine triphosphate (−30.5), Glucose (HHV 2,805) | confirmed; 30 ATP for each glucose, as in the older questions |
| Core pathways are found in all three domains (`an-old-pathway`) | CED 3.3.B.1 | confirmed |
| Stages of meiosis I and II; nondisjunction in either division (`two-kinds-of-division`, `cells_in_meiosis`) | CED 5.1.A, 5.2.A.1; W: Nondisjunction | confirmed |
| Hydrangea: blue in acid soil, pink in alkaline soil (`one-shrub-three-soils`) | W: Hydrangea macrophylla; W: Hydrangea (blue up to 5.5, purple between 5.5 and 6.5, pink from 6.5); CED, examples for 5.5 | confirmed. The first draft had pink at pH 7.0, now 7.5; the blind reader moved purple from 6.5 to 6.0 |
| Turtles without sex chromosomes: cool eggs give males, warm ones females, within a few degrees (`warm-nests`) | W: Temperature-dependent sex determination (pattern IA) | confirmed |
| Yeast has 16 chromosomes; plasmids are circles apart from the chromosome; histones (`four-kinds-of-genome`) | W: Saccharomyces cerevisiae, Plasmid; CED 6.1.A | confirmed |
| DNA on histones is protected from an enzyme, which leaves pieces in regular steps (`cut-between-the-beads`) | W: Nucleosome (about 200 base pairs a histone octamer in the first proposal) | the principle confirmed; 165 for yeast was not found on the page and is given as a result of the invented study |
| Short pieces on the lagging strand, joined by ligase; topoisomerase ahead of the fork (`pieces-left-unjoined`) | W: Okazaki fragments; CED 6.2.A.1 | confirmed |
| Cap and tail (`ends-of-a-message`) | CED 6.3.A.4; W: Five-prime cap, Polyadenylation | confirmed |
| Retroviruses (`a-virus-made-of-rna`) | CED 6.4.A.4; W: Reverse transcriptase | confirmed |
| Conjugation needs contact; transduction does not and is not stopped by an enzyme that destroys DNA; transformation is (`resistant-to-both`) | W: Transduction (genetics), Bacterial conjugation | confirmed |
| Five vegetables from wild cabbage and the parts that were enlarged (`one-wild-plant`) | W: Brassica oleracea | confirmed |
| Carbon-14: 5,730 years, usable to about 50,000 years (`between-the-ash`, `clocks_in_rock`) | W: Radiocarbon dating | confirmed |
| Vestigial pelvis of whales, eyes of blind cave fish, wings of the kiwi (`structures-with-little-use`) | W: Whale, Mexican tetra, Kiwi (bird) | confirmed |
| Eukaryotes: organelles, linear chromosomes, introns; introns are rare in bacteria (`four-cells-compared`, `where-the-introns-sit`) | CED 7.7.A.1; W: Intron | confirmed |
| Stamping colonies with velvet; resistance was there before the drug (`stamped-with-velvet`) | W: Replica plating; CED 8.7.A.3 | the method confirmed; the result is the classic one, in invented numbers |
| Punctuated equilibrium, gradualism, adaptive radiation, barriers (`two-tempos`, `songs-in-two-valleys`, `what_keeps_them_apart`) | CED 7.10; W: Punctuated equilibrium, Adaptive radiation, Reproductive isolation | confirmed |
| Earth 4.6, mild enough 3.9, oldest fossils 3.5 billion years ago (`when-did-life-begin`) | CED 7.12.A.1 | confirmed. W: Earliest known life forms lists disputed signs of up to 4.3 billion years: the table says "accepted" |
| Amino acids from simple gases and sparks (`sparks-in-a-flask`) | W: Miller–Urey experiment | confirmed; that oxygen prevents it is given only as a result of Flask 3 |
| RNA carries information and speeds up reactions (`which-came-first`) | W: Ribozyme, RNA world; CED 7.12.A.2 | confirmed |
| A grass seedling whose tip is covered does not bend toward light (`caps-and-collars`) | W: Coleoptile (Charles and Francis Darwin, 1880) | confirmed |
| Ground squirrels call near kin, at a cost (`calling-out-a-coyote`) | W: Belding's ground squirrel, Kin selection | females live near kin and give alarm calls, of two kinds: confirmed. That callers are caught more often is given as a fact of the invented study; from memory it holds for predators on the ground and not for hawks, so the hawk of the first draft is now a coyote |
| Producers at hot vents use hydrogen sulfide (`a-community-in-the-dark`) | W: Hydrothermal vent; CED 8.2.D.1 | confirmed |
| Steps of the nitrogen cycle; phosphorus comes from rock and has no common gas (`steps_of_nitrogen`, `phosphorus-in-two-fields`) | CED 8.2.B.6 and 8.2.B.7; W: Phosphorus cycle, Rhizobia | confirmed |
| Sickle cell allele and malaria (`why-the-allele-lasts`) | W: Sickle cell disease, Heterozygote advantage | confirmed |
| Nutrients, algae, decomposers, low oxygen (`green-water`) | W: Eutrophication; CED 8.7.C.1 | confirmed |
| Fossils shared by continents that were joined (`fossils-on-two-shores`) | W: Continental drift; CED 8.7.D.1 | the principle confirmed; the first draft named South America and Africa with invented percents, and the names were taken out |

## Faults found in what was there

| Where | Fault | Now |
|---|---|---|
| `bi_water`, hard | A solution of up to +0.4 MPa in water potential, and cells above zero: impossible without pressure | Cells and solutions at or below zero, in bars as on the exam's sheet; the hard tier works out both potentials |
| `repressor` and `transcription factor` | "A protein that binds DNA and helps control the rate of transcription" was offered as wrong for a repressor, which it describes | the two are no longer offered against each other |
| `ligand`, `reception`, feedback | "A hormone attaches to a protein on the surface of a target cell" beside "Endocrine signaling", "insulin is released" beside "Endocrine signaling": two fair answers | six more pairs kept apart |
| `selective permeability` | "A cell keeps a different mix of solutes inside than outside" fits the sodium-potassium pump | kept apart |
| `point mutation` | Defined as a change in one nucleotide pair, which covers a single base lost (W: Point mutation includes it), while a deletion was a wrong answer | "substitution", as in CED 6.7.A.1 |
| `codon` | "Each group of three bases in mRNA specifies one amino acid": not a stop codon | one example, GCU, alanine |
| `hydrogen bond` | Only between two molecules | "in the same molecule or in another" (CED 1.1.A.1, W: Hydrogen bond) |
| `nucleus` | "Transcription takes place inside this double-membraned compartment": so it does in mitochondria | "Nearly all of a eukaryotic cell's genes are transcribed ..." |
| `central vacuole` | "Most of the volume of a mature plant cell" as a rule | "can take up most" (W: Vacuole: usually over 30%, up to 80%) |
| Card of `bio_membranes` | "everything else needs a protein" | ions and large polar molecules do (CED 2.4.A.2, 2.4.A.3) |
| `carbon fixation` | Named rubisco, which the exam leaves out (CED 3.4) | "An enzyme in the stroma" |
| `mitotic_index`, hard | A block of cytokinesis was said to hold cells in telophase; such cells go on and have two nuclei | the block is of new nuclear envelopes |
| `lac_operon`, medium | "Lactose can no longer be made inside the cell", which E. coli does not do | extra copies of the repressor gene |
| `enzyme_curves`, medium | Enzymes tested at pH 0 or 100°C | the ends of the axis are not asked about |
| `bi_punnett`, medium | 1/2 was right in two thirds of the draws | the answer is drawn first |
| `pedigrees`, easy | "is a open circle" | "an open" |
| Notes of ten families | "Check the arithmetic", "Draw the Punnett square" | what the wrong value would mean |

## Not verified

- Four terms rest on the summary of a web search, not on an opened page: optimum pH, convergent evolution, logistic growth,
  density-independent factor. No piece in the log rests on memory alone.
- Of the older `hard_science.py` families two to four draws were read, not always four of each tier; their keys are solved by a test.
- The new graphs use kinds of figure that were already in the app (lines, bars, layers), but nobody has looked at these in the app.

## Blind reading, 29 December 2026 (blind-b)

162 questions of 54 sets and 72 draws of 12 computed types answered without the keys: all agreed. The 11 lessons read whole. Changed after it:

| Where | Fault | Now |
|---|---|---|
| `a-cell-within-a-cell` | The key said that the outer membrane of a mitochondrion came from the host. W: Symbiogenesis lists porins, shared with bacteria, in that membrane; S: the origin is disputed | the key is about the inner membrane only, and the explanation says that the outer one is debated |
| `condition_not_met` | Wind carried pollen from red clover to white clover: two species (W: Trifolium pratense, Trifolium repens), and no gene flow | two stands of one wild grass |
| `one-fuel-two-ways` | 2,800 kJ for "one mole of sugar" | glucose |
| `cells_in_meiosis` | Lizards and mammals with 8 or 10 chromosomes (from memory, their numbers are larger) | such small numbers only for insects and worms |
| `steps_of_nitrogen`, medium | The question described the step in the words of the right answer | it names the step |
| `clocks_in_rock`, `how_fast_it_grows`, `carbon_in_the_air` | Invented half-lives given as real; "3333 per year"; "in an island" | "Suppose that"; whole numbers; "between the island and the air" |
