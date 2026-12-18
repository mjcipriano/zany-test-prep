# AP Biology (`apbio`)

**Specification read:**
- *AP Biology Course and Exam Description*, https://apcentral.collegeboard.org/media/pdf/ap-biology-course-and-exam-description.pdf, effective Fall 2025.
- *AP Biology Updates Launching in 2025-26*, https://apcentral.collegeboard.org/courses/ap-biology/updates-2025-26: framework revised for 2025-26; exam sections, counts, timing and unit and skill percentages unchanged.
- *AP Biology Exam* page, https://apcentral.collegeboard.org/courses/ap-biology/exam: Monday 3 May 2027, hybrid digital (questions in Bluebook, free-response answers handwritten).
- Everything opened. No change for May 2027 was found.

## Verdict
The app is a vocabulary trainer for AP Biology, not exam practice. All 864 questions come from 129 term-definition-situation rows plus four calculation templates; none has a graph, table, diagram or experiment, and none belongs to a set. Unit names match the Fall 2025 framework, but about 13 of the 60 official topics have no question, most others rest on one or two terms, and four of the six science practices are untouched. What exists is mostly accurate.

## Coverage against the official outline
| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Chemistry of Life | 8–11% | `bio_chemistry` | 8.3% | thin (12 terms); 1.2 missing |
| 2 Cells | 10–13% | `bio_cells`, `bio_membranes` | 16.7% | over-weighted; 2.2, 2.3, 2.7–2.9 thin |
| 3 Cellular Energetics | 12–16% | `bio_enzymes`, `bio_energetics` | 16.7% | slightly over; 3.3 missing |
| 4 Cell Communication and Cell Cycle | 10–15% | `bio_signaling`, `bio_cell_cycle` | 16.7% | over-weighted; terms only |
| 5 Heredity | 8–11% | `bio_heredity` | 8.3% | thin; 5.1, 5.5 missing |
| 6 Gene Expression and Regulation | 12–16% | `bio_expression`, `bio_regulation` | 16.7% | slightly over; 6.1 missing, rest thin |
| 7 Natural Selection | 13–20% | `bio_evolution` | 8.3% | under-weighted; 6 of 12 topics missing |
| 8 Ecology | 10–15% | `bio_ecology` | 8.3% | under-weighted; 8.1 and cycles missing |

## Gaps
### G1. No data, figures or question sets
- Severity: High
- Kind: stimulus
- Official: 60 questions in 90 minutes, standalone or in sets of 4–5 on a shared stimulus (CED Exam Overview). Practices 2, 4 and 5 make up 32–52%. Of the CED's 15 sample questions, 8 use a figure or data table. My estimate: half or more of Section I needs a graph, table or diagram.
- App: 0 of 864 questions carry a stimulus; no sets; longest prompt 46 words.
- Suggested work: sets of 4–5 on one experiment. Figures in order of value: graphs with error bars; data tables (text tables would do at first); pathway and membrane models; cladograms; pedigrees; gels; food webs.
- Size: L

### G2. Practices 2, 3, 4 and 6 unpracticed
- Severity: High
- Kind: skills
- Official: Concept Explanation 25–33%, Visual Representations 16–24%, Questions and Methods 8–14%, Representing and Describing Data 8–14%, Statistical Tests and Data Analysis 8–14%, Argumentation 20–26%.
- App: 22% name or define a term; 60% match a one-sentence situation to a term; 11% name two situations; 8% (68) calculate. No question mentions a control group, a null hypothesis or an experiment.
- Suggested work: text-only families: identify the control or variable (3.C), state the null (3.B), predict the effect of a mutation, inhibitor or removed species (6.E), pick the evidence for a claim (6.B).
- Size: L

### G3. Statistics and most of the equations sheet missing
- Severity: High
- Kind: missing topic
- Official: the sheet gives standard deviation, standard error, chi-square with critical values, probability laws, Hardy-Weinberg, rates, exponential and logistic growth, Simpson's Diversity Index, water and solute potential, surface area and volume. Skills 5.B (error bars), 5.C (chi-square).
- App: Hardy-Weinberg from q² only (18), Punnett fractions (17), Ψ = Ψs + Ψp (13), 10% rule (11), logistic rate (6). Zero hits: chi-square, standard error, error bar, Simpson, iCRT, map unit; no surface-area-to-volume or exponential-growth calculation.
- Suggested work: one family per missing equation; a reference-sheet screen.
- Size: M

### G4. Unit 7 under-weighted and mostly absent
- Severity: High
- Kind: missing topic
- Official: 13–20%, twelve topics.
- App: 72 questions (8.3%) on 12 terms. Zero hits: cladogram, phylogeny, outgroup, molecular clock (7.9); fossil (7.6); pre- or post-zygotic, punctuated equilibrium, adaptive radiation (7.10); RNA world (7.12); fitness; Hardy-Weinberg conditions (7.5). Nothing on 7.3, 7.7, 7.8 or 7.11.
- Suggested work: two more Unit 7 skills (evidence and phylogeny; speciation and origins).
- Size: M

### G5. Unit 8 under-weighted; 8.1 and biogeochemical cycles missing
- Severity: High
- Kind: missing topic
- Official: 10–15%. The 2025-26 revision added the water, carbon, nitrogen and phosphorus cycles to 8.2.
- App: 72 questions (8.3%). Zero hits: phosphorus, carbon cycle, endotherm, ectotherm, decomposer, autotroph, kin selection, innate, learned, eutrophication; nitrogen only in a wrong option.
- Suggested work: skills for 8.1–8.2 and for 8.5–8.7.
- Size: M

### G6. Free response not offered
- Severity: High
- Kind: format
- Official: six questions, 90 minutes, 50% of the score.
- App: none, as `exam.yaml` states.
- Suggested work: self-marked prompts with a point checklist.
- Size: L

### G7. Heredity lacks meiosis, pedigrees and 5.5
- Severity: Medium
- Kind: missing topic
- Official: 5.1–5.5.
- App: zero hits for haploid, diploid, pedigree, phenotypic plasticity; no question on the stages of meiosis I and II; pleiotropy and mitochondrial inheritance only as wrong options.
- Suggested work: meiosis stages, sex-linked crosses, pedigrees (needs a figure), 5.5.
- Size: M

### G8. Holes in Units 1–4 and 6
- Severity: Medium
- Kind: thin topic
- Official: topics 1.2–1.7, 2.3, 2.7, 3.3, 3.4, 4.2–4.6, 6.1–6.8.
- App: zero hits for cholesterol, saturated, fluid mosaic, osmoregulation, membrane potential, thermodynamics, photosystem, oxidative phosphorylation, G protein, glucagon, G2, G0, purine, retrovirus, nonsense mutation, histone, inducible. Secondary and quaternary structure, smooth ER, telophase, ligase, primer, poly-A tail, transduction and conjugation occur only as wrong options.
- Suggested work: extend each table to 18–20 rows from the essential-knowledge list.
- Size: M

### G9. Tiers differ in distractors, not demand
- Severity: Medium
- Kind: level
- Official: harder questions need analysis of unfamiliar data.
- App: the same 258 situations serve all tiers; "hard" is term recognition with closer options, easier than a typical real question.
- Suggested work: reserve hard for G1 and G2 material.
- Size: M

### G10. Lessons and explanations teach little
- Severity: Medium
- Kind: other
- App: the 36 lessons are 12 cards repeated for three tiers; each lists a skill's first 8 terms, so the rest (proto-oncogene, microRNA, keystone species and others) and all four calculations are never taught. Explanations restate the definition (median 105 characters); wrong-option notes are generic.
- Suggested work: per-tier cards, worked calculations, explanations of why the nearest wrong option fails.
- Size: M

### G11. Timed-test mix and score estimate
- Severity: Medium
- Kind: weighting
- Official: unit ranges above.
- App: 60 questions drawn from one pool, so Unit 7 averages 5 (official 8–12) and Units 2 and 4 ten each. The "Estimated AP score" rests on recall and will overstate readiness (my judgement).
- Suggested work: draw by unit quota; reword the caption.
- Size: S

### G12. Arguable keys
- Severity: Medium
- Kind: accuracy
- App: ids listed below.
- Suggested work: rewrite two signaling rows; add class-versus-instance pairs to `OVERLAPS`.
- Size: S

## Outside the specification, wrong or unsuitable
- A phosphatase switching a pathway off is keyed "phosphorylation cascade": `apbio-bio-bio-signaling-hard-b0004`, `-hard-b0006`, `-hard-q01`, `-hard-q03`.
- Receptor specificity keyed "ligand": `apbio-bio-bio-signaling-medium-q04`, `-hard-b0007`, `-hard-q04`.
- Second defensible option: `apbio-bio-bio-chemistry-medium-b0004` (DNA base pairing against "nucleic acid"), `-medium-q02` (starch synthesis against "carbohydrate"), `-medium-q08`, `-easy-b0009` (hemoglobin against "protein"), `apbio-bio-bio-membranes-hard-q11`.
- Twin distractors: `apbio-bio-bio-regulation-medium-q06`, `-easy-b0005`.
- Rubisco is named (`apbio-bio-bio-energetics-medium-q12` and six others); the CED excludes Calvin-cycle enzyme names.
- "organised" in `exam.yaml` is British spelling. Nothing unsuitable for teenagers; nothing follows a superseded framework.

## Sample read
Beyond the pack: 96 questions (eight per skill, all tiers), about 30 more in targeted checks, 8 lessons, both generators and all 258 authored wrong definitions. Wrong definitions are well made; answer position is balanced; the key is the longest option 20% of the time. "Which situation illustrates X" borrows other terms' situations, which causes the second-answer cases. Every calculation I checked was correct.

## Not checked
- The other ~690 questions one by one.
- The CED's sample-question figures (text extraction only) and released exams; the figure share is an estimate.
- Score cutoffs and app rendering.
