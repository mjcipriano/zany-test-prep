# v3.21: grammar and evidence types, notes questions (log `satrw`)

Covers the computed types of `rw_gen.py`, `rw_extra.py`, `rw_act.py`, the pools
`rw_synthesis.py` and `rw_concision.py`, and the notes questions of the short texts.

## What the official pages say (read December 28, 2026)

- **Assessment Framework for the Digital SAT Suite, Table A34** (satsuite.collegeboard.org):
  the reading and writing testing points are the same for SAT, PSAT/NMSQT and PSAT 8/9; only the
  text complexity differs (no grades 12-14 texts in PSAT 8/9). Conventions points: linking and
  boundaries of clauses, supplements, end marks, agreement, verb forms, tense and aspect,
  modifier placement, genitives and plurals.
- **Answer explanations of official SAT practice tests 4 to 11** (satsuite.collegeboard.org): no
  explanation tests hyphens or quotation marks; none calls a conjunction beside an adverb
  ("and moreover") or a semicolon before a conjunction an error. Tested and formerly missing here:
  the end mark of direct and indirect questions, a title before a name without commas, and pairs
  of plural and possessive nouns. `punct_hyphen` and `punct_quotation` were removed for that reason;
  `bnd_end_mark`, `punct_title_name` and `punct_two_nouns` were added.
- **ACT English standards** (www.act.org): reflexives, who and whom, parallelism, shifts of
  person, comparatives and superlatives, confused words. Hyphens and quotation marks are on no list.

## Statements in the transition, boundary and agreement sentences

Read on Wikipedia on December 28, 2026 (**page opened**) unless the row says *search*, which means that only
the summary of a web search was read.

| Statement in a question | What the page says |
|---|---|
| A spacecraft launched in 2024 will fly past Europa dozens of times | [Europa Clipper](https://en.wikipedia.org/wiki/Europa_Clipper): launched October 14, 2024; 49 flybys planned |
| 'Jeans' comes from the French name for Genoa | [Jeans](https://en.wikipedia.org/wiki/Jeans): "Gênes, the French word for Genoa, is the origin of the word" |
| The snowshoe hare turns white in winter | [Snowshoe hare](https://en.wikipedia.org/wiki/Snowshoe_hare): "in winter ... a longer coat of white fur" |
| Many desert plants store water in their stems; a cactus can be as much as 90 percent water | [Cactus](https://en.wikipedia.org/wiki/Cactus): the stem stores it; "up to 90% of the total mass" |
| Deep mud slowed the French at Agincourt in 1415; the smaller English army won | [Battle of Agincourt](https://en.wikipedia.org/wiki/Battle_of_Agincourt): thick mud, French knights sank to the knees; English "vastly outnumbered" |
| A modern needle looks much like a bone needle | [Sewing needle](https://en.wikipedia.org/wiki/Sewing_needle): eyed bone needles 45,000 to 25,000 years old |
| Bamboo is ready to cut within a few years | [Bamboo](https://en.wikipedia.org/wiki/Bamboo): culms ready for construction "within about three to seven years" |
| Venice's posts have held because the mud keeps air away | *Search*: a 2025 study of piles in Venice and Amsterdam, decay very slow for lack of oxygen ([Delft](https://repository.tudelft.nl/file/File_a5ecfdac-472d-415d-ab48-3ed48f3a2c64)) |
| Wind farms make nearly three times as much electricity as in 2015 (it said "capacity has tripled in a decade") | [Wind power](https://en.wikipedia.org/wiki/Wind_power): "wind generation has nearly tripled since 2015" |
| Desert tortoises spend most of the year in burrows that shelter other animals | [Desert tortoise](https://en.wikipedia.org/wiki/Desert_tortoise): at least 95% of their lives in burrows, useful to other reptiles, mammals, birds and invertebrates. It said "dozens of other species"; now "many other animals" |
| Lichens grow on bare rock and help to turn it into soil | [Lichen](https://en.wikipedia.org/wiki/Lichen): they break down minerals, "by which rocks are gradually turned into soil" |
| Vanilla has no natural pollinator outside its range and is pollinated by hand; the flower lasts a day | [Vanilla](https://en.wikipedia.org/wiki/Vanilla): hand pollination used worldwide; one day: *search* ([American Orchid Society](https://www.aos.org/orchids/orchid-breeding-and-hybridizing/pollinating-the-vanilla-flower)) |
| Octopuses squeeze through small gaps, change color and texture, open jars, solve mazes | [Octopus](https://en.wikipedia.org/wiki/Octopus): all four |
| Octopuses are color-blind (lessons) | *Search*: one type of light-sensing cell; "most octopuses" ([Scientific American](https://www.scientificamerican.com/article/octopuses-are-colorblind-heres-how-they-see-the-world/)); the lesson speaks of one octopus in its example passage |
| Morse code can be sent with a flashlight | [Morse code](https://en.wikipedia.org/wiki/Morse_code): sound, radio, visible light |
| The first malaria vaccine was more than thirty years in the making | [RTS,S](https://en.wikipedia.org/wiki/RTS,S): created in the late 1980s, endorsed by the WHO in October 2021 |
| The bar-tailed godwit flies more than 7,000 miles nonstop | [Bar-tailed godwit](https://en.wikipedia.org/wiki/Bar-tailed_godwit): 7,260 miles in eight days in 2007 |
| A hummingbird must feed many times an hour | [Hummingbird](https://en.wikipedia.org/wiki/Hummingbird): highest metabolic rate for its weight of any warm-blooded animal, up to 99 wingbeats a second in small ones; *search*: 14 to 18 feeding bouts an hour ([Stanford](https://web.stanford.edu/group/stanfordbirds/text/essays/Hummingbird_Foraging.html)) |
| Crows have bent wire into hooks | [New Caledonian crow](https://en.wikipedia.org/wiki/New_Caledonian_crow): Betty bent a straight wire into a hook |
| Ants lay scent trails; honeybees dance, and the angle shows the way | [Pheromone](https://en.wikipedia.org/wiki/Pheromone): food trail pheromones; [Waggle dance](https://en.wikipedia.org/wiki/Waggle_dance): the angle gives the direction |
| Sea otters eat sea urchins, and kelp thrives where they live | [Sea otter](https://en.wikipedia.org/wiki/Sea_otter): keystone species that controls urchins, which damage kelp |
| Coral reefs cover less than one percent of the ocean floor and shelter a quarter of marine species | [Coral reef](https://en.wikipedia.org/wiki/Coral_reef): less than 0.1%; at least 25% |
| Some spider silk is stronger than steel by weight | [Spider silk](https://en.wikipedia.org/wiki/Spider_silk): "Weight for weight, silk is stronger than steel" |
| Antarctica holds most of the planet's fresh water | [Antarctic ice sheet](https://en.wikipedia.org/wiki/Antarctic_ice_sheet): about 61% |
| Migrating birds fly at night by the stars; lights draw them off course | [Bird migration](https://en.wikipedia.org/wiki/Bird_migration) (stars); [Ecological light pollution](https://en.wikipedia.org/wiki/Ecological_light_pollution) (lights, collisions) |
| Volcanic ash enriches soil | [Andosol](https://en.wikipedia.org/wiki/Andosol): most such soils are very fertile |
| Glaciers leave valleys in the shape of a U | [U-shaped valley](https://en.wikipedia.org/wiki/U-shaped_valley) |
| Mangroves slow waves, and the shore behind them erodes less | [Mangrove](https://en.wikipedia.org/wiki/Mangrove): they reduce erosion from surges, waves and tides |
| Frogs return to the pond where they hatched | *Search*: adult wood frogs return to the pond where they first bred; up to 18% of the young breed in another pond |

## The 33 rewritten notes sets

| Set | Page |
|---|---|
| Hummingbirds: about 80 beats a second in some small ones; energy use | [Hummingbird](https://en.wikipedia.org/wiki/Hummingbird) |
| Perseids: every August; dust of the comet Swift-Tuttle | [Perseids](https://en.wikipedia.org/wiki/Perseids): "60 or more per hour" at the peak |
| Sea turtles: warmer sand, more females; same beach every two to four years. **The first draft said "every year"; corrected** | [Sea turtle](https://en.wikipedia.org/wiki/Sea_turtle) |
| Corals that release their eggs on one night after a full moon | [Coral reef](https://en.wikipedia.org/wiki/Coral_reef): sometimes three to six days after a full moon |
| Bogs hold very little oxygen, so what lies in them hardly rots | [Bog body](https://en.wikipedia.org/wiki/Bog_body): "almost completely anaerobic"; a canoe about 10,000 years old came out of a Dutch bog ([Pesse canoe](https://en.wikipedia.org/wiki/Pesse_canoe)) |
| An acre of marsh holds more carbon than an acre of woods; drained, it gives it off | *Search*: marshes hold three to five times as much carbon per acre as tropical forests, and disturbed soil gives it off as carbon dioxide ([NOAA](https://oceanservice.noaa.gov/ecosystems/coastal-blue-carbon/)) |

The other sets are about invented towns, schools and projects.

## Usage (web search, summaries read, pages not opened)

| Point | What the search showed | In the app |
|---|---|---|
| Farther, further | [Merriam-Webster](https://www.merriam-webster.com/grammar/is-it-further-or-farther-usage-how-to-use): both are used for distance; only "further" means "more" | "Further" is not offered as an error for a distance |
| Ensure, insure | [Merriam-Webster](https://www.merriam-webster.com/grammar/how-to-use-insure-vs-ensure-vs-assure): often interchangeable for making certain | "Insure" is not offered as an error |
| Number, amount | [Chicago](https://www.chicagomanualofstyle.org/qanda/data/faq/topics/Usage/faq0304.html), Garner and others: number for what is counted | Asked; "quantity" is not offered |
| Less, fewer | Fewer for plural countable nouns; exceptions for time, distance, money and "ten items or less" | Asked only with plain counted things |
| Prepositions (comply with, consist of, insist on, differ from, consistent with, capable of) | On lists of writing centers and of a Macmillan handbook. Not found in the searches, and so from memory: adjacent to, superior to, independent of, identical to, apologize for, famous for, based on, preferable to | Asked; the wrong ones are never used by careful writers |
| Affect, effect; lie, lay; principal, principle | Cambridge Dictionary's blog and writing centers give the rules used here; the other pairs are named on such lists without a rule in the summary | Asked |
| "To protect the plants, the beds were covered" | A Canadian guide and Grammarbook call such phrases dangling; Grammarbook also accepts some that apply to the whole sentence | Not offered as an error |

Added by the second reader (blind-j; web search, summaries read, pages not opened):

| Point | What the search showed | In the app |
|---|---|---|
| Comma between two short clauses joined by "and" | [Chicago Q&A](https://www.chicagomanualofstyle.org/qanda/data/faq/topics/Commas.html): called for unless the clauses are very short; the College Board's explanations speak of "two longer main clauses" (read) | The clauses are long enough to need it |
| Hardly, scarcely, barely | [Macmillan handbook](https://digfir-published.macmillanusa.com/writershelp/writershelp_ch5_112.html) and others: they count as negatives | "Couldn't hardly" is an error |
| "Myself" for "I" or "me" | [Merriam-Webster](https://www.merriam-webster.com/grammar/putting-myself-where-me-or-i-usually-goes): standard, but disputed; other guides advise against it | Offered as an error only in a pair ("Theo and myself"); a strict editor's rule, open to dispute |
| Confused pairs (lie and lay, principal and principle, cite and site, allude and elude, precede and proceed) | [NIU](https://www.niu.edu/writingtutorial/grammar/commonly-confused-words.shtml) and other writing centers give the rules used here | Asked |

## State of the work and what is left

Done: all types rebuilt so that the options do not give the answer away (`test_rw_tells.py`);
33 notes questions rewritten; a reason of its own for 126 wrong options that shared one sentence;
the lessons read against the changed types and corrected; a new type for their/there/they're and your/you're.

Left: nothing of this part that is known; the usage rows of `ui_*` rest on memory where no source is named above.
