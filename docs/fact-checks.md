# Fact checks

The owner's rule (December 2026): facts in content are looked up, not written from
memory. This file records what was checked, where, and what changed. Add to it whenever
hand-written content states something about the real world.

**Notes by batch.** From v3.19.0 each batch of work has its own notes in
[`docs/fact-checks/`](fact-checks/), with every page read, every change and what was not
confirmed. This page holds the earlier passes and the summary.

| Notes | What was looked up | Result |
|---|---|---|
| `fact-us.md` | all 465 descriptions, causes and effects of the 155 AP U.S. History events; the 930 wrong ones read, doubtful ones looked up | 407 confirmed, 52 reworded, 6 not found in some part; 40 wrong options replaced because they had contributed to the event |
| `fact-world.md` | the same 444 clauses of the 148 AP World History events | 378 found, 39 reworded, 23 found in part, 4 not found; 35 wrong options replaced |
| `fact-terms.md` | 105 Human Geography definitions, the terms the glossaries lacked, and the items earlier passes left unconfirmed | 5 definitions reworded, one Psychology definition changed, no key changed |
| `fact-scenes.md` | the 1,080 example situations of four AP courses, and the general statements of the 84 single passages | 22 situations and 12 passages reworded, no key changed; about 30 details not found |
| `hist-us.md`, `hist-eu.md`, `hist-world.md` | the texts and the claims of the AP history source sets | listed there |
| `sat-craft.md`, `sat-ideas.md`, `sat-evidence.md`, `sat-notes.md` | the third batch of SAT-suite short texts | listed there |
| `frq-*.md` | the official format of each free-response section, and claims in tasks and model answers | listed there |
| `hard-*.md` | the formulas and settings of the questions that need several steps | listed there |
| `v320-refsheets.md` | v3.20.0: every formula, constant and table of the reference sheets against the official sheets for May 2027 | four Statistics rules of an older edition removed, 16 Physics equations added, small corrections in Chemistry, Biology and CSP; 1,560 of 1,564 table cells agree and the other four are rounding; the Environmental Science sheet could not be read |
| `v320-psat.md`, `v320-typed.md`, `v320-grammar.md` | the scope, weights, scores and entry rules of the SAT suite, ACT descriptions, usage rules, and the facts in 115 new PSAT texts | read on the official pages; absolute value refiled, several PSAT topics put right; pages disagree on margin of error |
| `v320-verify-ap.md`, `v320-hl-math.md`, `v320-hl-science.md`, `v320-hl-data.md` | what eleven AP courses test and grade, for the hard-tier lessons and the exam layouts | layouts confirmed; law of sines and cosines, a buffer calculation and a slope formula removed as outside the exams |
| `v320-hl-social.md` | the same for Psychology, Government, Human Geography, the histories and English, and the facts in their hard-tier lessons | confirmed or corrected; required cases and documents complete |
| `v320-lit.md`, `v320-lang.md` | first publication and wording of 24 older texts, and the figures in the student drafts | all published by 1927, wording compared with a second edition where there is one; most figures in the drafts rest on search results |
| `v320-hist-us.md`, `v320-hist-world.md`, `v320-hist-eu.md` | the sources and claims of 90 new history source sets | listed there, with what rests on search results only |
| `v320-images.md` | the borders and labels of eight historical maps, and the rights of the pictures | five faults of the dataset corrected; approximate borders listed |
| `dec16-apes.md` | 16 December 2026, before the ledger existed: every definition, situation, wrong answer and number of AP Environmental Science at v3.5.0 against the course description and agency pages | 10 defensible wrong answers replaced, numbers corrected, 24 terms added; a few values not confirmed (listed at its end) |
| `dec16-csp-lit-terms.md` | the same for AP Computer Science Principles (terms, pseudocode against the reference sheet, 868 programs traced by hand) and the 48 literary terms | binary-search questions reworked, 16 terms added; 42 literary definitions not compared with an outside glossary |
| `dec16-econ.md` | AP Macroeconomics and Microeconomics at v3.6.0: terms, wrong answers, 13,500 calculations recomputed, monetary policy against the current course description | listed there; sources were read through page summaries |
| `dec16-euro.md` | the first source check of AP European History (90 rows, 810 wrong answers, ten passages; 20 rows added) | 15 rows corrected, 55 wrong answers replaced; most rows rest on one source; seven claims not confirmed (listed there). `hist-eu.md` is the later pass |
| `dec16-lit-texts.md` | first publication year and public-domain basis of the 24 AP Lit texts added at v3.5.0, with the page each date was read on | all 24 first published in 1930 or earlier |

The pages were read through a tool that summarizes a stored copy and sees the first
100,000 characters of a long article. Most are Wikipedia articles.

Scope of the first pass (21 December 2026): the hand-written SAT-suite short texts
(`short_texts.py`, `short_texts2.py`), the ACT English essays (`act_essays.py`) and the
ACT Science sets (`act_science_sets.py`). Each claim was read against the page named.
"W:" is the English Wikipedia article of that title, as served on the day.

**Not covered by this pass:** the generated question families and the concept tables of
the nineteen AP courses (checked later, below and in the notes), the reading passages in `passages*.py`, and the older science
scenarios. Those were written before the rule and have had specification reviews
(`docs/gap-report.md`) but no claim-by-claim source check.

## Changed because the source disagreed or did not support the claim

| Item | Was | Now | Source |
|---|---|---|---|
| Short text "The Jar of Coins" | The average bid is close to the jar's true value | The average estimate was well below the true value and the average winning bid above it | Bazerman and Samuelson (1983) as reported: jars worth $8.00, average estimate $5.13, average winning bid $10.01 |
| Notes "the Dust Bowl" | Drought began in 1931; 2.5 million had left by 1940 | A dry period began in 1930; about 3.5 million moved out between 1930 and 1940 | W: Dust Bowl |
| "Sponges Under the Ice" | Sponges doubled in number within a few years; a large one "must be centuries old" | Roughly tripled between two surveys four years apart; "thought to grow and multiply very slowly" | Fillinger et al. (2013), abstract and the Alfred Wegener Institute release |
| "A Night's Rest" | Hummingbirds feed about every fifteen minutes | May visit a thousand or more flowers a day | W: Hummingbird |
| "A Coin-Flip Bet" | Most refuse a bet to win $110 or lose $100 | Most refuse unless the win is about twice the loss | W: Loss aversion (losses weigh about twice as much) |
| "No Bones" | An adult the size of a basketball passes through a coin-sized opening | Even a large octopus passes through a gap little more than an inch wide | W: Octopus |
| "Singing Dunes" | Heard for miles; "not the wind"; a person scooting down starts it; grains dry | Up to 105 decibels; the sound comes from slumping sand, set off by wind or by a person walking near the crest; grains round, of a certain size, at a certain humidity | W: Singing sand |
| "Paper Cuts" | Paper has a ragged edge that tears the skin | The thin edge stimulates many pain receptors in a small area; the cut bleeds little, so they stay exposed | W: Paper cut |
| "Why Honey Keeps" | Honey in a sealed jar from an ancient tomb | Honey thousands of years old found by archaeologists | W: Honey (which notes that none has been found edible in Egyptian tombs) |
| "The Canal Opens" | A tenth of the wagon cost; New York out-shipped three ports combined within fifteen years | Costs fell by about 95 percent; New York became in effect the Atlantic port of the Midwest | W: Erie Canal |
| "After the Elms" | Most elms died between the 1930s and the 1970s; the "one tenth" planting rule | Between the 1930s and the 1980s; the lesson stated without a figure | W: Dutch elm disease (over 75% lost by 1989); W: Ulmus americana |
| "The Waggle Dance" | "Some now suspect" the errors are useful | The proposal is given to an invented biologist | W: Waggle dance does not state the hypothesis |
| Notes "monarch butterflies" | The migrating generation lives about eight months | Lives about eight times as long as summer generations | W: Monarch butterfly migration |
| Notes "New Caledonian crows" | Young wild crows watch adults for months | Replaced by the hand-raising study: four juveniles that never saw an adult all used twig tools | Kenward et al., Nature 433 (2005) |
| "Six Questions" | Marshals "rode from house to house"; frontier settlements missed | Federal marshals; contemporaries, the president among them, believed many were missed | W: 1790 United States census |
| "Deep Light" | Dark below about a thousand meters | Below a few hundred meters | W: Aphotic zone (200 to 800 m by definition) |
| "Coral Records" | Bands record water temperature for centuries before thermometers | Bands hold clues to climate; an unbroken year-by-year account | W: Sclerochronology |
| "Why Onions Sting" | The gas forms a mild acid in the eye | The gas irritates the nerves of the eye | W: Onion |
| Pair "Open Offices" | Badges; conversation fell by more than half | Method not named; conversation "fell sharply" | W: Open plan (the paper itself could not be fetched) |
| Pair "Novels and Faces" | A lifetime link between fiction and reading faces "holds up" | Only the failed replication is asserted; the link is posed as a possibility | Camerer et al., Nature Human Behaviour (2018): the replication of Kidd and Castano failed |
| Pair "Blue and Green" | "Experiments show" | "In one experiment" (an invented one) | W: Linguistic relativity and the color naming debate does not report it |
| Pair "The Hand Axe" | Changed little for over a million years | Kept the same basic form for well over a million years | W: Acheulean (1.95 million to 130,000 years ago, with later refinement) |
| Notes "the Panama Canal" | Shortened New York to San Francisco by about 8,000 miles | No figure; the route crosses Gatun Lake, 85 feet above sea level | W: Panama Canal (two pages gave no mileage) |
| Notes "the bar-tailed godwit" | Nearly doubles its weight in fat | Builds up the greatest fat load of any migratory bird studied | W: Bar-tailed godwit |
| Notes "the Hubble Space Telescope" | Error one-fiftieth the thickness of a hair | Edge too flat by about 0.002 millimeters | W: Hubble Space Telescope (2,200 nanometers) |
| Essay "Eighty-Six Characters" | Demonstration in 1821 with father and daughter in separate rooms; learned "in weeks"; thousands of readers | Early 1820s; leaders spoke words, he wrote them, his daughter read them back; "by 1825, most Cherokees could read and write" | W: Sequoyah; W: Cherokee syllabary |
| Essay "Rings of Glass" | Car headlight; "most" light scattered; beam seen about twenty miles away; lens "several feet thick" | Car tail light; "much" was lost; more than twenty miles; "extremely thick" | W: Fresnel lens |
| Essay "Made to Be Used" | Links for most of the century were a road and an unreliable ferry; corduroy | The ferry did not run from 1962 to 2006; cotton | W: Boykin, Alabama; W: Quilts of Gee's Bend |
| Essay "Fix It First", added sentence | A microwave part holds a charge when unplugged | A transformer and capacitor produce a very high voltage | W: Microwave oven |
| Essay "Half a Lawn" | Goldfinches came for coneflower seeds | Goldfinches hung from the seed heads | W: American goldfinch |
| Essay "Exploring on Paper" | "Months later" the earthquakes were mapped | "Later" | W: Marie Tharp |

## Confirmed as written

Telephone numbers in Lowell in 1879 (W: Telephone number). The Great Molasses Flood:
date, 2.3 million gallons, 21 dead, 150 injured, thin steel, oversight by licensed
architects and engineers (W: Great Molasses Flood). Hydrothermal vents seen in 1977 on
the Galápagos Rift (W: Hydrothermal vent). Appalachian Trail: almost 2,200 miles, 1937,
trail clubs and volunteers, about a quarter of thru-hikes succeed (W: Appalachian
Trail). Hilma af Klint: 1862 to 1944, 1906, twenty years, over 600,000 visitors.
Katherine Johnson: 1953 to 1986, Shepard's trajectory, Glenn's request, 2015. Svalbard
Global Seed Vault: 2008, mountain and permafrost, 2015 withdrawal for the Syrian gene
bank. Kudzu: planted for erosion control in the 1930s with government payment, a foot a
day, shades out other plants. Antikythera mechanism: 1901, sponge divers, at least 30
gears, about 2,100 years old, inscriptions read by X-ray tomography, nothing comparable
for well over a thousand years. Green Belt Movement: 1977, Kenya, more than 51 million
trees; a small stipend per seedling and the first African woman to win the Nobel Peace
Prize, 2004 (W: Wangari Maathai). Tongue map: Hänig 1901, misread. Mary Anning. Iron
gall ink: standard for some 1,400 years, darkens, can eat through the page. John Snow
and the Broad Street pump, 1854. Safety bicycle and the penny-farthing. The British
boycott of slave-grown sugar from 1791 (W: Free-produce movement). Lichenometry. Coral
bleaching. Sea otters, urchins and kelp. Palimpsests under ultraviolet light. Ice kept
under straw or sawdust. Tide pools. Bats: echo delay for distance, Doppler shift for
movement. The ice trade to Calcutta in 1833, packed in sawdust (W: Frederic Tudor).
Wood frogs: 65 to 70 percent of body water frozen, no heartbeat. Via Salaria. Agloe, New
York. Caloric theory. Tree rings and cross-dating. Saharan dust and Amazon phosphorus.
The dodo's image and its leg bones. California drawn as an island from 1603 into the
eighteenth century, after Ulloa (1539). Coase on private English lighthouses. The
recognition heuristic. Tigers' stripes unique to each animal; camera traps used to
estimate populations. Rosetta Stone: 196 BC, three scripts, 1799, 1822. Giant sequoia:
western Sierra Nevada, largest by volume, bark to 3 feet, cones closed up to 20 years,
fire. Gutenberg Bible: Mainz, 1454 or 1455, 160 to 185 copies, 49 survive, most on
paper. Godwit: 11,680 km (7,260 miles) in eight days without feeding, organs shrink.
Hubble: 1990, 1993 repair in spacewalks. Phillis Wheatley: 1761, London 1773, first book
of poetry by an African American, Boston publishers declined, freed soon after. Shield
volcanoes and stratovolcanoes; Mauna Loa; Mount Fuji. Dinosaur color from melanosomes
(Anchiornis crest, Sinosauropteryx tail bands). Hardin and Ostrom on the commons. Marie
Tharp: women barred from the ships, 1952, about six profiles, Heezen's dismissal, the
earthquake epicenters, 1957, 1977, Berann, her name left off papers. Sequoyah: a
silversmith who never learned English, twelve years, 86 characters, suspicion of
witchcraft, the Cherokee Phoenix in 1828. Fresnel: the Cordouan lighthouse in 1823,
earlier reflectors. Gee's Bend: the bend of the river, work clothes and flour sacks,
Houston in 2002 and then the Whitney. Autumn leaf color: carotenoids always present,
chlorophyll production stops, veins close and trap sugars, anthocyanins, warm sunny days
and cool nights (U.S. Forest Service, "Science of Fall Colors"; W: Autumn leaf color).
Right-to-repair laws in several states (W: Electronics right to repair). The lunar
terminator and crater shadows.

ACT Science sets. Saturation of dissolved oxygen in fresh water at 0, 5, 10, 15, 20 and
25 °C (14.6, 12.8, 11.3, 10.1, 9.1, 8.3 mg/L), and 10.8 at 12 °C and 8.4 at 24 °C:
California State Water Resources Control Board, DO fact sheet 3.1.1.0, and the same
values in the Engineering ToolBox table. Planets: NASA Planetary Fact Sheet (distances
57.9, 108.2, 149.6, 228.0 and 778.5 million km; periods 88.0, 224.7, 365.2, 687.0 and
4,331 days; mean temperatures 167, 464, 15, −65 and −110 °C; Venus 92 bars) and the NASA
Mars Fact Sheet (6.36 millibars, 95.1% carbon dioxide). The pendulum periods follow
from T = 2π√(L/g), checked by test.

## Second pass (21 December 2026): three AP courses

**AP Psychology.** The definitions in `psych_gen.py` were compared with the key-terms
pages of OpenStax *Psychology 2e* (chapters 2 to 12 and 14 to 16). About 95 of the 148
terms appear there, and every one agrees in substance; nothing was changed. Not on those
pages, and so not confirmed: perceptual set, the representativeness heuristic, social
facilitation, insight, framing, reliability, validity, general intelligence, stereotype
threat, growth mindset, the spacing effect, the serial position effect, theory of mind,
scaffolding, working memory, selective attention, the coping terms, learned
helplessness, resilience, gratitude, the two drug classes, the placebo effect and active
listening. The claims that fluid intelligence declines with age and crystallized
intelligence rises are not on the pages. Only definitions were compared, not the
example situations.

**AP Biology.** The definitions in `bio_gen.py` were compared with the key-terms pages
of OpenStax *Biology 2e* (chapters 2 to 12, 14 to 16, 19 and 45). About 85 of the 129
terms appear there, and every one agrees in substance; nothing was changed. One
difference of usage: the app calls any nonprotein helper of an enzyme a cofactor, where
OpenStax keeps "cofactor" for inorganic ions and "coenzyme" for organic ones. Not on
those pages: noncompetitive inhibitor, DNA polymerase, semiconservative replication,
frameshift mutation, polygenic inheritance, natural selection, parasitism, the
speciation, signaling-feedback and community terms. Only definitions were compared.

**AP World History.** The year of each of the 112 dated events in `world_gen.py` was
checked against Wikipedia's century pages and timelines, and where those were silent,
against the event's own article. All agree, with one change: the Spanish conquest of the
Inca Empire is now dated 1532 (the capture of Atahualpa), as the sixteenth-century page
has it, not 1533. Start years that the sources give as a range were left: Vasco da
Gama's voyage (1497 to 1499; he reached India in 1498), the closing of Japan (edicts
from 1633 to 1639; the app uses the edict of 1635), Peter the Great's reforms (the
Grand Embassy of 1697 and 1698), the Boxer Rebellion (1899 to 1901), Watt's engine
(conceived 1765, patented 1769), the World Wide Web (invented 1989, released outside
CERN in 1991, public in 1993) and Pachacuti (1438 by the standard chronology). The 36
undated developments, and the "what led to it" and "what followed" columns, were not
checked.

**AP U.S. History.** The year of each of the 148 dated events in `apush_gen.py` was
checked against Wikipedia's period timelines of United States history and, where those
were silent, the event's own article. All agree; nothing was changed. Years the sources
give as a span were left at the usual textbook year: Massachusetts Bay (settlers 1628,
charter 1629, the Winthrop fleet 1630), the Pequot War (1636 to 1638; the app uses
1637), the Valladolid debate (1550 to 1551), the Hartford Convention (December 1814 to
January 1815), Shays' Rebellion (1786 to 1787), the Black Codes (1865 to 1866) and the
Marshall Plan (proposed 1947, enacted 1948). The causes and effects were
checked later (`fact-checks/fact-world.md`).

**AP U.S. Government.** The definitions in `gov_gen.py` were compared with the key-terms
pages of OpenStax *American Government 3e* (chapters 2 to 7, 10 to 13, 15 and 16); every
term found there agrees. The fourteen court decisions, the six Federalist and
Anti-Federalist essays, the amendments, the pocket veto, cloture, the discharge
petition, the War Powers Resolution, the two civil rights laws, the Emancipation
Proclamation, the Gettysburg Address, the Letter from Birmingham Jail and *The Wealth of
Nations* were each checked on Wikipedia; Federalist No. 39 against its text (Avalon
Project) and Brutus No. 1 against Wikipedia's page on the essay. Nothing was changed.
Not confirmed against a source: the voting-model terms (rational-choice, retrospective,
prospective), tracking poll, logrolling, linkage institution, political efficacy and
the example situations.

**AP Human Geography.** There is no open textbook glossary for this course, so about 45
of the 132 definitions in `hug_gen.py`, the ones that state something checkable (the
models and theories, the indexes, the survey systems, the 200-mile zone, the rates and
ratios, the diffusion types), were each checked on Wikipedia. All agree. One example
situation was cut down: Indian wheat harvests "doubled in the 1960s" is now "rose
sharply from the late 1960s", since the pages give no figure and date the new seeds to
1966 to 1968. Not confirmed: the boundary types other than relic, sequent occupance,
the bulk-reducing and bulk-gaining rule, and the plain vocabulary (push factor,
toponym and the like), which was not looked up.

**SAT, PSAT and ACT reading passages (the 84 single passages).** For each informational
passage in `PASSAGES`, the sentences that name a person, place, date or figure
were checked against the subject's Wikipedia page (two against other sources, named
below). Fiction and opinion pieces were skipped. Changed, with the questions that
quoted them:

| Passage | Was | Now | Source |
|---|---|---|---|
| The Color of Thought | "millions" of pigment sacs | "great numbers" | W: Chromatophore gives no count |
| Gifts of the Volcano | Etna "terraced with vineyards and lemon groves"; Merapi "some of the most densely settled farmland in the world" | "vineyards and orchards"; "thousands of people live on the flanks of Merapi" | W: Mount Etna, Mount Merapi |
| A House for Every Book | founded "around 300 BCE"; "papyrus rotted in a damp climate" | "in the third century BCE"; the papyrus clause is cut | W: Library of Alexandria |
| Dances in the Dark | von Frisch worked it out "in the 1940s" | decade removed | W: Karl von Frisch dates the work earlier |
| Keeping the Light | nearly all U.S. keepers withdrawn "by the 1990s" | clause cut | not on W: Lighthouse or Lighthouse keeper |
| A Vault for Seeds | "about eight hundred miles from the North Pole"; needed "once", in 2015, by a seed bank "near Aleppo" | "in the Arctic archipelago of Svalbard"; one depositor, in 2015 and again in 2017, a seed bank in Syria | W: Svalbard Global Seed Vault |
| First on the Rock | lichens "release weak acids that crack the rock" | "slowly break down the minerals in the rock" | W: Lichen |
| The Number That Was Nothing | zero "met resistance from merchants who trusted Roman numerals" | "only gradually displaced Roman numerals" | W: 0, Arabic numerals (Italian merchants adopted them early) |
| The Quiet Buffer | "most of the original tidal marsh" of San Francisco Bay is gone | "more than a third of the original bay was filled in" | W: San Francisco Bay |
| The Secret Ballot | American states began "in the late 1880s" | "in the 1880s" | W: Secret ballot (1884 to 1891) |
| Bubbles of Old Air | "the longest continuous record" | "one continuous record" | W: Ice core (800,000 years is given, "longest" is not) |
| When Noon Moved | "a few cities held out for years" | cut | not on W: Standard time |
| Dancing Directions | recruits "often land a hundred meters off target" | a few degrees of error "can end up hundreds of meters off course" | W: Bee learning and communication |
| Noon by Agreement | the railroads divided "the continent" into four zones; "some towns refused outright" | "the country"; "many small towns and cities objected" | W: Time in the United States, History of time in the United States |
| Scrubbing the Centuries | "five hundred years of soot" | "nearly five hundred years" | W: Restoration of the Sistine Chapel frescoes |
| The Cold Sleep | must feed "every few minutes"; heart slows to "a few dozen" beats | "a thousand or more flowers a day"; "as few as fifty" | W: Hummingbird |
| The Commuter's Bargain | several thousand households, twenty minutes each way, life satisfaction, a 19 percent raise | more than twenty thousand workers, twenty minutes a day, job satisfaction, a 19 percent pay cut | University of the West of England, Commuting and Wellbeing study (2017 press reports) |
| The Moon's Hidden Side | locking took "hundreds of millions of years" | "a very long time" | W: Tidal locking gives no span |
| First on the Stone | the lichen "secretes weak acids" | "chemically etches the rock" | W: Lichen, Weathering name no acids for lichens |
| Not Lead at All | a storm "uprooted a tree and exposed" the graphite | "a deposit was found in northern England" | W: Pencil |
| Islands of Heat | city centers "as much as seven degrees Celsius warmer" at night | "nearly three degrees" | W: Urban heat island (1.1 to 2.8 °C) |
| Where the Holes Weren't | the bomber story told as plain fact | "As the story is usually told" | W: Abraham Wald, Survivorship bias confirm the group and the armor question, not the details |
| Thirty Cents an Hour | the Nobel letter came "in 1925" | "a few years later" | W: Henrietta Swan Leavitt says 1924 |
| The Pump on Broad Street | "more than five hundred" dead in ten days; "seventy" brewery men | "more than three hundred"; number removed | W: 1854 Broad Street cholera outbreak |
| A Meteorologist's Geology | matching rock belts in Scotland and North America; pushed "by tides" | sentence cut; "forces arising from the Earth's rotation" | W: Alfred Wegener, Continental drift |
| The Diagram | she came back "in 1856" | year removed | not on W: Florence Nightingale |
| Storage Locker | "about four hundred dollars"; an "abandoned" locker | price removed; "a storage locker whose rent had gone unpaid" | W: Vivian Maier |
| Galloping Gertie | "solid steel girders"; "after about an hour ... a six-hundred-foot section" fell | "steel plate girders"; "at about eleven o'clock the center span" | W: Tacoma Narrows Bridge (1940) |

Confirmed as written: Gutenberg, the tardigrade, the draisine and the bicycle's steps,
microplastics, fog nets, California as an island, the waggle dance's angle code and its
rate of about one second per kilometre (University of Sussex LASI pamphlet), canal
cargoes, pepper, the bat's 200 calls a second, zero in India, wetlands and Hurricane
Sandy ($625 million; Narayan and others, *Scientific Reports*, 2017), the Australian and
British ballot dates, the Aswan dam and the Nile delta, Velcro, kelp, the sparrow's song
window (Stanford "Vocal Development" essay), antifreeze fish, apprenticeships,
carbon-14, Luna 3, flying buttresses in the twelfth century, the hot-hand studies of
1985 and 2018, Conté's pencil, Leavitt's pay and her 1912 result, the tulip mania and
Goldgar's study, Mary Anning (the Geological Society admitted women in 1919), Wegener's
1912 proposal and Mesosaurus, Betty the crow's wire, Nightingale's first winter and her
election in 1858 (W: Royal Statistical Society), the taxi drivers' larger rear
hippocampus (W: Hippocampus), and Seattle's later school start (University of
Washington news release and the *Science Advances* paper, 2018).

Not confirmed and left: coral cores read "under X-ray" and "back centuries" (the pages
checked say only "multidecadal"; three questions rest on the claim). In "The Commuter's
Bargain" the statement that commuters rarely got a matching raise is not in the study.
"Switching Costs" (bilingual children) follows the shape of published meta-analyses but
its figures are invented. The studies in "Measuring the Night", "Counting the Reef" and
"The Flood as Remembered" are invented. Also not confirmed and left, because questions
rest on them: the critic who compared buttresses to crutches ("Walls of Glass"); the
mint experiment's figures of 3, 14 and 23 percent ("The Price of a Gift"); the
workhouse in the Broad Street passage; the 25,000 streets, six miles, three or four
years and sixteen drivers in "The Knowledge"; William Farr's part in "The Diagram"; and
the 2016 report of wild crows bending twigs in "Betty's Hook". Only sentences with a
name, date or figure were checked, so a plain general statement in a passage may still
be unchecked. The paired texts, the long passages and the AP English Language passages
are covered in the next entry.

**Long passages, paired texts and AP English Language passages (after v3.15.1).** The
nine informational long passages in `passages_long_sets.py` were checked the same way.
Confirmed: live music for silent films and sound in the late 1920s (W: Silent film);
Viollet-le-Duc's restorations and his aim of a "complete state" (W: Eugène
Viollet-le-Duc); Ruskin's view that restoration was destruction (W: John Ruskin);
Agassiz and the ice age, 1837 (W: Louis Agassiz); erratics, their Latin name and the
flood explanation (W: Glacial erratic); quorum sensing in *Vibrio fischeri* and the
Hawaiian bobtail squid (W: Quorum sensing). Nothing was changed. Not confirmed: the
exact wording of the Ruskin quotation in "What Is an Old Building?". The other long
passages state no names, dates or figures. The 29 paired texts are opinion pieces and
the nine AP English Language passages are personal essays with invented particulars; a
scan for names, dates and figures found nothing to check in either.

**The details left open in v3.15.1, and AP Chemistry (v3.15.2).** Each detail that the
earlier entries list as not confirmed was looked for again:

| Detail | Result | Source |
|---|---|---|
| Coral cores read under X-ray, back centuries | Confirmed; left as written | UCAR Climate Data Guide, "Coral geochemical records"; Australian Institute of Marine Science, coral cores page |
| Mints and tips: 3, 14 and 23 percent | Confirmed. The waiter's words are now "for you nice people", as the accounts give them | Strohmetz, Rind, Fisher and Lynn (2002), as reported in secondary accounts; the paper itself was not read |
| Broad Street workhouse and brewery | Confirmed: 535 inmates, five deaths, its own pump-well; "above seventy" brewery men. "Seventy" is restored | John Snow's own account (Michigan State University John Snow archive) |
| Deaths in the Broad Street outbreak | Snow wrote of "upwards of five hundred" fatal attacks in ten days; Wikipedia gives more than 300 deaths by 10 September. The passage says "more than three hundred", which both support | same archive; W: 1854 Broad Street cholera outbreak |
| The Knowledge: 25,000 streets, six miles of Charing Cross, three or four years | Confirmed; left as written | W: Taxis of the United Kingdom; Transport for London, "Learn the Knowledge of London" |
| A critic compared buttresses to crutches | Not found. Now "one nineteenth-century historian thought the buttresses destroyed the grace and harmony of the exterior", with "crutches" as the author's own image; three questions reworded | James Fergusson, *A History of Architecture* (1899 edition, Heidelberg University Library scan) |
| Wild crows seen bending twigs "fourteen years later" | That wild crows shape hooked stick tools is confirmed; the year is not. Now "Years later" | W: Tool use by non-humans |
| Ruskin's sentence on restoration | Wording not found. The quotation is replaced by a paraphrase, "itself a kind of destruction" | W: John Ruskin |
| William Farr's part in "The Diagram" | Not confirmed by any page read; cut in v3.15.3 | |
| Sixteen drivers in Maguire's first study | Not confirmed; cut in v3.15.3 | |

**AP Chemistry.** The 68 hand-written concept questions in `chem_gen.py` (intermolecular
forces, gases, kinetics, thermochemistry, electrochemistry and free energy, bonding and
solids) were turned into plain statements and checked against the chapter summaries of
OpenStax *Chemistry 2e* (chapters 5, 7, 9, 11, 12, 16 and 17) and, where a summary was
silent, against Wikipedia (Vapor pressure, Intermolecular force, Alloy, Ionic compound,
Metallic bonding, Graphite, Kinetic theory of gases, Galvanic cell, Faraday's laws of
electrolysis, Gibbs free energy, Specific heat capacity). About 45 statements were
confirmed and none was contradicted; nothing was changed. Not found on the pages read:
the paper chromatography item, the sign rules linking ΔG°, K and E°, the cell voltage
reaching zero at equilibrium, and why ionic crystals are brittle. The computed
questions in the course are covered by tests, not by this check.

**Last loose ends (v3.15.3).** The two details still unconfirmed were cut instead of
left: "The Diagram" no longer names William Farr, and "The Knowledge" no longer gives
the number of drivers scanned; the options that mentioned them were reworded. Two AP
European History rows whose "what followed" only restated the event now give a
consequence checked on Wikipedia: the Dutch Golden Age led to naval wars with England
over trade (W: Anglo-Dutch Wars), and after Italian unification the pope refused for
decades to recognize the kingdom (W: Roman Question). What has not been checked at all
is listed, with sizes and sources to use, in `docs/handoff.md`.

**Terms the glossaries lacked (v3.15.4).** Section pages of OpenStax *Biology 2e* (6.5,
14.3, 14.6, 17.1, 33.3, 45.6 and the chapter 18 key terms) and *Psychology 2e* (2.3, 7.3,
9.2, 9.3, 14.4 and 16.2), and four Wikipedia pages, were read for terms that the second
pass could not confirm.

- *Biology, now confirmed:* noncompetitive inhibitor, semiconservative replication,
  frameshift mutation, natural selection, allopatric and sympatric speciation, negative
  and positive feedback, mutualism, commensalism, parasitism (including that the host is
  not usually killed quickly), keystone species, invasive species, and trophic cascade
  (W: Trophic cascade). Still not confirmed: DNA polymerase and polygenic inheritance.
- *Psychology, now confirmed:* reliability, validity, the placebo effect, the
  representativeness heuristic, theory of mind, problem-focused and emotion-focused
  coping, learned helplessness, the two drug classes, active listening, social
  facilitation (W: Social facilitation) and the serial position effect (W: Serial-position
  effect). Still not confirmed: perceptual set, insight, framing, general intelligence,
  stereotype threat, growth mindset, the spacing effect, scaffolding, working memory,
  selective attention, resilience and gratitude.
- *Changed:* crystallized intelligence "tends to increase with age" is now "tends to hold
  steady or grow through most of adulthood". The page has it rising, then level, then
  declining after about 65 (W: Fluid and crystallized intelligence). The same page
  confirms that fluid intelligence declines.

Only definitions were compared, not the example situations.

**The boulder passage (v3.16.0).** What the two students in "The Boulders of Tanner Field"
say about ice and water was checked before it was written: glaciers carry boulders far
from their source rock, and floods can carry them too (W: Glacial erratic); what a glacier
drops is unsorted, clay to boulders together, with scratched and polished stones (W: Till).
The basic science that four other questions of the new sets rest on (balanced forces at a
steady speed, chlorophyll and green light, surface area and reaction rate, a control) is
textbook material and was not looked up separately. All the data are invented.

**Data questions for five AP courses (v3.17.0).** The data are invented. The published
values and rules they are measured against, and where each was looked up (W: Wikipedia):

- Chi-square at p = 0.05: 3.84, 5.99 and 7.81 for one, two and three degrees of freedom
  (W: Chi-squared distribution). The draft had 7.82 for three.
- Heats of combustion of methane, propane, ethanol and carbon: 890.7, 2,219.2, 1,367 and
  393.5 kJ/mol, used as 890, 2,220, 1,370 and 394 (W: Heat of combustion). Decomposition of
  CaCO₃: +178 kJ/mol, from the heats of formation −1,206.9, −635.1 and −393.5 (W: Standard
  enthalpy of formation).
- Cloture: 60 votes (W: Cloture). Rank-size rule: the city of rank n has about 1/n of the
  largest city's people, and a primate city breaks the rule (W: Rank–size distribution).
- Yerkes–Dodson: performance rises with arousal and then falls, and peaks at a lower level
  for harder tasks (W: Yerkes–Dodson law).
- *Not looked up separately, as textbook rules:* the genetic code, base pairing, R, h and c,
  the 68 and 95% rule, two thirds to override a veto or propose an amendment and three
  fourths of the states to ratify one, von Thünen's rings, the 70 rule for doubling time and
  the 100 ÷ √n estimate of a margin of error.

**Terms the glossaries lacked (v3.17.0).** Eleven of the 14 left open in v3.15.4 now agree
with a page read: DNA polymerase, polygenic inheritance (W: Polygene), perceptual set (W:
Set (psychology)), insight, framing, general intelligence (W: G factor), growth mindset (W:
Mindset), the spacing effect, scaffolding, working memory and, with a change, stereotype
threat. That page reports a dispute over how large the effect is outside the laboratory, so
"can lower performance" is now "may lower performance". Resilience, selective attention and
gratitude were not looked up.

**Reasoning questions (v3.18.0).** They rest on textbook laws and models: the Physics 1
equations, supply and demand, aggregate demand and supply, loanable funds, the money and
currency markets, Boolean algebra. The formulas, tables and programs were checked by
computing them; none of the laws was looked up separately. The market data, firms and banks
are invented.

## Left as invented, by design

Studies, researchers, towns and characters in the short texts are invented unless named
above. Several follow the shape of well-known findings (the testing effect, chess
memory, the sunk-cost theater tickets); none is presented under a real researcher's
name.
