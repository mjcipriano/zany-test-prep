# fact-terms: definitions, unconfirmed items and textbook rules (22 December 2026)

Pages were read through a page reader working from stored copies, one question per clause
("supported, contradicted or absent, from this page only"). "W:" is the English Wikipedia article.
"Dorrell" is the glossary of Dorrell and Henderson, *Introduction to Human Geography* (LibreTexts).
"UT" is the University of Texas at Austin AP Human Geography Unit 4 glossary. "NOVA" is the Northern
Virginia Community College edition of the open textbook. Albert and Fiveable are exam-review sites:
weaker sources, used only where nothing better was reached. Only the definition of each term was
compared, not its example situations, unless said.

## 1. AP Human Geography definitions (`hug_gen.py`)

The ledger does not name every one of the 45 definitions checked earlier, so everything it does not
clearly cover was read again: 105 of the course's 132 rows, some for the second time. All agree in
substance except the five under "Changes".

- **Unit 1 (12).** Absolute and relative location (W: Location (geography)); site, situation, formal and
  functional region, map scale (NOVA and Dorrell); perceptual region (Albert; NOVA has "vernacular
  region"); choropleth map, distance decay, time-space compression, environmental determinism (W, own
  articles).
- **Population (5).** Arithmetic density, carrying capacity (Dorrell); population pyramid (W); pronatalist
  policy (W: Natalism); antinatalist policy (W: Population planning, for Singapore; Albert).
- **Migration (12).** Push and pull factor, forced migration (W: Human migration; Dorrell); guest worker,
  remittances, brain drain (Dorrell); refugee (W: Refugee); internally displaced person, flood victims
  included (W); chain migration (W); intervening obstacle (Tutorialspoint page on Lee's theory);
  transhumance (Dorrell); step migration (W), changed.
- **Culture (8).** Cultural landscape, placelessness (Dorrell; W: Placelessness describes such landscapes
  but does not speak of a loss); sequent occupance (Albert; Dictionary of Geography blog; the SAGE entry
  on Whittlesey treats it as a chain of stages); acculturation (W), assimilation (W: Cultural
  assimilation, which notes that some scholars use the two words alike); syncretism (W, mainly of
  beliefs); cultural relativism, ethnocentrism (W).
- **Language and religion (12).** Language family, lingua franca, creole, pilgrimage (Dorrell); dialect (W:
  usually regional, though the word also covers social varieties); pidgin (W); universalizing religion
  (Dorrell, NOVA, Albert); ethnic religion (W: Ethnic religion, NOVA; the tie to a place only in Albert);
  ethnic enclave, ethnic cleansing, secularism (W); toponym (W: Toponymy).
- **States and boundaries (10).** State, nation, nation-state, stateless nation, sovereignty (UT);
  multinational state, gerrymandering (Dorrell); antecedent, subsequent and superimposed boundary (UT,
  Albert, Fiveable). UT describes a subsequent boundary as one that changes with the landscape; the other
  two say drawn after settlement, along cultural lines, as the app does.
- **Political power (12).** Unitary state, federal state, devolution, centripetal and centrifugal force (UT);
  supranational organization (W: Supranational union; UT); balkanization, irredentism, neocolonialism,
  choke point, shatterbelt (W); colonialism, changed.
- **Agriculture (9).** Subsistence, intensive, extensive and shifting (W); commercial, agribusiness (Dorrell);
  plantation (Dorrell and W: Plantation economy; "usually in the tropics" only in Fiveable); Green
  Revolution (W: 1940s to the late 1980s); desertification, changed.
- **Cities (7).** Central business district (W; land costs rise toward the center: transportgeography.org);
  gentrification (W, which calls the evidence on displacement mixed; the app says costs rise);
  suburbanization, urban sprawl, redlining, edge city (W); primate city (Dorrell: "more than twice"; W has
  "at least twice"; left).
- **Development (7).** Gross domestic product, informal economy (Dorrell); fair trade, sustainable
  development, ecotourism, commodity dependence (W); microfinance, changed.
- **Industry (11).** The four sectors (W: Economic sector; W: Quaternary sector of the economy); bulk-reducing
  (Dorrell, NOVA, W: Alfred Weber); bulk-gaining: San José State University (Watkins), transportgeography.org
  and the Washington State University edition of the open textbook say heavier or bulkier than the inputs and
  near the market, while W: Alfred Weber and NOVA describe a product as heavy as its materials; left with
  three sources; agglomeration, special economic zone, comparative advantage, outsourcing (W);
  deindustrialization, changed.

## 2. AP Psychology (`psych_gen.py`)

Resilience: confirmed (W: Psychological resilience). Selective attention, and the noisy party example:
confirmed (W: Attention). Gratitude: changed. Its link with well-being and the "three good things" diary are
confirmed (W: Gratitude; Harvard Health, which adds that most studies cannot show cause).

## 3. Items the ledger lists as not found or not confirmed

- **Chemistry.** K above, at and below 1 against the sign of ΔG°, and ΔG° = −RT ln K (OpenStax *Chemistry
  2e* 16.4); ΔG° = −nFE°, the signs of E° and K, F = 96,485 C/mol (17.4); ΔS positive when an endothermic
  change is favorable at high temperature (16.4); voltage zero at equilibrium (W: Nernst equation; Ellgen's
  LibreTexts thermodynamics text, 17.18); voltage falling as the cell runs, and raised when Q is below 1
  (Albert); why ionic crystals are brittle (CK-12 *Introductory Chemistry*, LibreTexts, 8.9); diamond slow to
  become graphite (W: Diamond). Paper chromatography: W: Paper chromatography gives a polar stationary phase,
  a nonpolar solvent and the rule that the more soluble travels farther; the dye example follows but is not
  stated.
- **U.S. Government.** Logrolling, linkage institution, political efficacy, tracking poll (W; the last under
  Opinion poll); rational-choice, retrospective and prospective voting (Fiveable; for retrospective also a
  Duke University lecture page). Prospective voting was found only on Fiveable.
- **Biology.** Apoptosis, digits and damaged DNA included (W). The ledger does not name each term that the
  second pass missed; the others it names were settled in v3.15.4 and v3.17.0. The usage note on "cofactor"
  stands.
- **"The Commuter's Bargain" (SAT, PSAT, ACT).** The sentence that commuters rarely got a matching raise was not
  in the study: replaced (below).
- **The basic science behind v3.16.0.** Zero net force at a steady velocity (W: Newton's laws of motion),
  chlorophyll a poor absorber of green (W: Chlorophyll), surface area and rate (W: Reaction rate), the purpose
  of a control (W: Scientific control): confirmed.

## 4. Rules listed under v3.17.0 as not looked up

- Genetic code: all 64 codons of `ap_data_bio.CODON` were compared by script with the table as read from W: DNA
  and RNA codon tables, and agree; W: Genetic code gives the same.
- Base pairing, two and three hydrogen bonds (W: Base pair); template read 3' to 5', U for T (W: Transcription
  (biology)).
- R = 8.314 J and 0.08206 L·atm per mol·K (W: Gas constant); h = 6.626 × 10⁻³⁴ J·s (W: Planck constant);
  c = 299,792,458 m/s (W: Speed of light). The app's 0.0821, 6.63 × 10⁻³⁴ and 3.00 × 10⁸ are these rounded.
- 68, 95 and 99.7% (W: 68–95–99.7 rule).
- Two thirds of each house for an override and to propose an amendment, three fourths of the states to ratify
  (National Archives transcript of the Constitution, Art. I sec. 7 and Art. V).
- Von Thünen: dairying and vegetables, wood, grain, ranching, by transport cost and rent (W: Johann Heinrich
  von Thünen). The app's graph leaves out the wood ring.
- Rule of 70, for populations too (W: Doubling time).
- 100 ÷ √n: no page read states the formula. The examples in *Scientific American* ("How can a poll of only
  1,004 ...": 100 people, 10 points; 250, 6; 1,004, 3; 4,000, 1.5) fit it, as does W: Opinion poll (1,000
  people, about 3 points). Pew Research Center supports adding the two candidates' margins when judging a lead.

## Changes

| Where | Before | After | Source |
|---|---|---|---|
| Step migration | migration to a distant destination in stages | migration made as a series of smaller moves | W: Step migration (Ravenstein's short moves; nothing about distance) |
| Colonialism | a state establishing settlements and imposing its rule on another territory | a state controlling another territory, imposing its rule and sometimes sending settlers | W: Colonialism, asked three times: settlers mark one of four types; UT |
| Desertification | the degradation of dry land into desert through overuse and drought | the degradation of land in dry regions through overuse and drought | UN Convention to Combat Desertification, Article 1; W: Desertification |
| Microfinance | the provision of small loans to people who lack access to banks | small loans and other financial services for people without access to banks | W: Microfinance; Dorrell |
| Microfinance, a wrong option (`wrong_concepts.py`) | large loans from international banks to governments | large loans from international banks to the governments of poor countries | length only |
| Deindustrialization | the decline of manufacturing employment in a region | the decline of manufacturing activity and jobs in a region | W: Deindustrialization; Dorrell |
| Redlining, first situation | Banks marked minority districts on maps and denied mortgages there. | Lenders denied mortgages in minority districts that maps marked as risky. | W: Redlining (a federal agency and private appraisers drew maps) |
| Gratitude | appreciation for what one has, a practice linked to greater well-being | thankful appreciation for what one receives, a habit linked to greater well-being | Harvard Health; W: Gratitude |
| "The Commuter's Bargain", passage | Yet they rarely received anything close to that much in extra pay, and most did not move. | In a separate study, people who had longer commutes also reported lower well-being overall. | Stutzer and Frey, "Stress That Doesn't Pay" (abstract only; the paper could not be read) |
| The same, evidence question: right option, its note and the explanation; main-idea question: note on the "nineteen percent" option | quoted the old sentence | say that satisfaction fell as much as after a nineteen percent pay cut; the figure is a loss, not a raise | |

No answer key changed.

## Checks

AP Human Geography, AP Psychology, SAT, PSAT, PSAT 8/9 and ACT were regenerated and compared with the committed
bank by script. No question was added or removed. Changed: 43, 12, 5, 5, 0 and 5; each differs only by the
rewordings above, except one Human Geography question on colonialism, whose options also come in a different order.
The validator passes for all six; right answer longest in 26% (Human Geography) and 25% (Psychology).

## Counts

- Human Geography: 105 definitions read: 100 confirmed (parts found only on a weaker source are named above),
  5 changed; 1 situation changed.
- Psychology: 3 read: 2 confirmed, 1 changed.
- Unconfirmed items: Chemistry 4 subjects confirmed (chromatography by inference); Government 7 terms confirmed;
  Biology 1; v3.16.0 4; passages 1 changed.
- Textbook rules: 8 groups, 7 confirmed; the 100 ÷ √n rule by worked examples only.

## Not checked

Other example situations (another agent's task); the physics, economics and Boolean laws that the v3.18.0 entry says
were not looked up; the last sentence of "The Commuter's Bargain" (that people seem unable to get used to a commute);
"financial analysts" as quaternary workers (W lists "financial planning").
