# PSAT 8/9: every text and its questions (v3.21, `texts3`)

28 December 2026. 184 pieces, 264 questions: 18 passages and 6 pairs (the ACT has them too, with the same questions), 160
short texts. All 264 were answered from a blind sheet, in batches, before any key was opened: 264 of 264 agree with the key.
Then every option, note and explanation was read. The basis of each piece is in `content/reviews/log/texts3.jsonl`.

The brief for this round said that the shared passages had never been checked against a source. They had: in December, claim by claim, in
`../fact-checks.md` (names, dates, figures) and `fact-scenes.md`, section 2 (general statements), through a tool that answers
questions about a page. This time the raw text of the pages was read. W is the English Wikipedia article of that name.

Only Wikipedia could be opened. Other hosts refused the connection, so for them there is only the summary of a search; those
statements are marked *search*.

## Changed because the page did not bear it out

| Passage | Was | Now | Source |
|---|---|---|---|
| Stairs for Boats | uneven rivers "kept boats from traveling far inland"; a weir "was the end of the line"; "No pump is needed" | "many boats"; "often"; "Usually" | W: Lock (water navigation) |
| The Survivor | smaller than a grain of salt; the tun can "be boiled" | no bigger than a grain of sand; survives "a short spell of boiling heat" | W: Tardigrade: about 0.5 mm; up to 149 °C "for short periods of time" |
| Keeping the Light | the lights shine "more reliably than ever"; nobody looks out now | when a bulb burned out, a machine swung in a new one; keepers withdrawn "from most towers" | W: Automatic lamp changer; W: Lighthouse keeper (51 staffed in Canada alone). No page compares reliability |
| The Machine That Walked | "People mocked it"; "cheap" travel | roads so rutted that it was hard to balance; some towns banned it from footpaths; "cheap" cut | W: Karl Drais; W: Dandy horse. That it was mocked is *search* only |
| Seeing With Sound | "Texture comes through"; moths tuned "to exactly those frequencies" | "Finer detail"; "to the calls of bats" | W: Animal echolocation; W: Ultrasound avoidance |
| A Vault for Seeds | "Hundreds of thousands of varieties"; "Only one depositor has needed it so far: in 2015 and again in 2017" | "More than a million samples"; "The first to need it"; some of the new seeds went back | W: Svalbard Global Seed Vault (1,355,591 accessions, June 2025). A third withdrawal, 2019: *search* |
| Reading the Weather Before Radio | "Swallows fly low before rain" | "often fly low" | Royal Meteorological Society, as noted in `fact-scenes.md`; read again as *search*: "to a certain extent, yes" |
| The Price of Pepper | the voyages "undid the trade" | "undid the scarcity"; the price "in Europe fell" | W: Black pepper: the price declined, "though the total value of the import trade generally did not" |
| Stones Out of Place | moraines mark the farthest advance | terminal moraines do | W: Moraine |
| More Than Books | in most cities the library is "the only" free indoor place; people without an address "receive mail" there | "one of the few", in "many cities"; people without a home can spend a cold day there | mail at a library was not found; the rest is *search* |
| Travelers Without Legs | burdock seeds wear hooks and ride for miles; a seedling "usually loses" | the burs have the hooks; "for miles" cut; "often loses" | W: Arctium, Velcro, Seed dispersal |
| Small Pieces, Wide Reach | plastic breaks up "until the pieces are too tiny to see. These microplastics" | "until many are too tiny for us to see" | W: Microplastics: up to 5 mm |
| Pair on notes by hand | students who write by hand "consistently" remember more; it held "in several experiments" | the finding of an invented psychologist, whose tests the second author questions | *Search:* one experiment had the warning; a direct repetition found no clear advantage |
| Following the Sun (graph) | one solar panel gives 6 kilowatts | 600 watts | W: Solar panel: 75 to 600 W |

## Confirmed

| Statement | Page |
|---|---|
| Volcanic soils hold potassium and phosphorus; vineyards and orchards on Etna; thousands live on Merapi (Gifts of the Volcano) | W: Volcano; Mount Etna; Mount Merapi |
| Noon in Chicago was 11:50 in St. Louis and 12:31 in Pittsburgh | worked out from the longitudes, 87.6°, 90.2° and 80.0° west, at four minutes a degree |
| Stations with several clocks, one for each railroad; people who held to local time | *search:* American Heritage |
| Kelp of 30 m and more; urchin barrens; otters hunted from 1741 to 1911; kelp back where they return | W: Kelp; Kelp forest; Sea otter; Keystone species |
| A halo around the moon often means rain within 24 hours | W: Halo (optical phenomenon); Cirrostratus cloud |
| A plant makes many seeds because few of them live | W: r/K selection theory |
| A touch-me-not throws its seeds "a meter or more" (left open in `fact-scenes.md`) | W: Impatiens: "up to several meters" |
| The inventor of Velcro and his dog; maple seeds turn as they fall | W: Velcro; Samara (fruit) |
| Hummingbird, octopus, paper cut, honey, onion, dust from the Sahara, straw and ice, sourdough, pollen, the shadows at Syene, open offices, "I goed", tests and memory, a coin under a floor, hamsters | the article of each; named in the log |
| Under the Ice: ice shelters the life below it (was *search* in `v320-psat.md`) | W: Ice |

## Still from a search summary only

Rock stations without a boat for weeks; microplastics in human blood; several clocks in one station; what libraries do for people with
nowhere to go; homework and achievement in the early grades; paper against screens; what people who work from home say of
it; goldfish studies since the 1950s; black and gray as the usual colors of a bridge.

Also the case for people on Mars ("Boots on Mars", two opinions): a paper of the University of Colorado puts a person in the field far
ahead of a rover. No piece rests on memory.

Wikipedia gives both 1895 and 1896 for the volume with "We Wear the Mask"; the title line keeps 1896.

## Other faults mended

- **Quotations that are not in the passage.** 24 phrases in quotation marks were not in their passage. Eight were an older wording
  of it, one of them in a question ("the bargain is uneasy", "still untangling", "more than gold", a "built of sound" image);
  the others were changed forms or names of a word sense. `tools/tests/test_passage_quotes.py` now compares
  them for both PSATs. Run over the SAT's passages it finds 18, some of them only a word sense in quotation marks (`TESTS`
  in that file).
- **Wrong options that nobody would choose** ("to store bars of gold", "a set of numbered instructions for building a bicycle at
  home"): replaced in 15 of the 18 passages. The right answer was not the longest because the silly ones were padded
  ("whatsoever", "nearly every single day").
- **A stem that fitted one option.** "The passage is organized mainly as a shift from" had one option with a "to" in it.
- **Pairs in which "the author" spoke of "the author".** All six are now two people arguing.
- **Hard questions answered by one sentence of the passage**, in Travelers Without Legs, Stones Out of Place and Seeing With Sound.
- Five people named Ines and two named Priya in one test: four and one renamed.

## Not done

- The SAT's lessons pick passages by their place in the order of density. Each reworded passage was fitted to its old place; `sat`,
  `psat`, `psat89` and `act` build after the merge with `integrate/v3.21`.
- The new options were read again by the one who wrote them, not by a second reader.
- Levels were not moved. "Under the Floor" (easy) is harder than its level.
