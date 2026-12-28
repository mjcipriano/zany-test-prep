# PSAT texts: the review of December 2026 (`v321-psat-texts`)

All 203 `set:` pieces of the PSAT (284 questions): 18 passages, 7 pairs, 178 short texts. The passages and six of
the pairs are also on the ACT and were read there too. Log: `content/reviews/log/texts2.jsonl`.

## How

- **Blind.** All 284 questions were answered from a sheet without keys, in four batches, each batch's answers
  written down first. Agreement with the keys: 284 of 284. Then every explanation and every note was read.
- **Facts.** Earlier notes were cited where they hold the lookup. For the rest, and wherever a statement looked
  doubtful, the raw text of the Wikipedia article was read on 28 December 2026 ("W:" below). Pages with a plus sign
  had been checked before and were opened again here.
- The brief said that the shared passages had never been checked. They had: names, dates and figures and the general
  statements of all 84 are in `docs/fact-checks.md` and `fact-scenes.md`. This pass opened the pages again for the
  18 of the PSAT, claim by claim, and closed what those two notes had left open.

## Facts changed

| Text | Was | Now | Source |
|---|---|---|---|
| Noon by Agreement | "A train running on a timetable built from dozens of local noons was a train waiting to collide with another" (each railroad in fact kept one time of its own) | "In 1853 two trains met head-on on a single track in New England because their conductors' watches disagreed." One stem now asks about the time "before the railroads", not "before 1883" | W: History of time in the United States (Valley Falls, August 1853); W: Standard time |
| The Carpenter's Daughter | the Society took up a collection "when she was dying, in 1847"; it "did not admit women until 1919"; she wrote "to a friend"; her name was "usually" left out | in 1846, on hearing that she had cancer; "no woman could be a full member until 1919"; "in a letter"; "often" | W: Mary Anning; W: Geological Society of London (women as Associates from 1907, as Fellows from 1919) |
| Storage Locker | three photographs described, which no page read mentions (a boy with a filthy face, women in furs, a shadow on a lawn) | old people in a Polish neighborhood, women dressed too grandly, her own shadow | W: Vivian Maier (Maloof on "Old Polish Downtown" and "garishly dressed dowagers"; Epstein on her shadow) |
| First on the Stone | the lichen is "usually" "the first living thing to arrive" | "one of the first living things to arrive" | W: Lichen: "among the first living things to grow on fresh rock" |
| Counting the Reef | "Surveys of one large reef system" (invented, told as real); "share of coral cover" beside "colonies" | the invented biologist Ines Carvalho counts colonies on one reef; full recovery after the second event took that reef more than a decade | rule 6 of `question-rules.md`. How heat is added up: W: Coral bleaching (degree heating weeks). Recovery: a search gave from under two years to more than ten, so no general rule is stated |
| The Violet Bedroom | the letter describes "his painting", as if it were the one in Chicago | he painted the room three times, the letter is about the first, the one in Chicago is another | W: Bedroom in Arles |
| Walls Without Mortar | Caton-Thompson dug "in 1929" (a search summary) | "in the late 1920s" | W: Gertrude Caton Thompson (invited 1928, published 1931) |

## The seven pairs, rewritten

Each text spoke of itself from outside ("School uniforms, the author argues, ease ..."), and most wrong options could
not be chosen by anyone ("clothing of some kind is worn by students inside the classroom"). The seven now have two
people speaking for themselves, and 16 new questions whose wrong options misread one text or the other. What they say
about the world:

| Pair | Statement | Source |
|---|---|---|
| clocks | saved coal in the First World War | W: Daylight saving time |
| | after the change in spring, more traffic accidents and a "modest" rise in heart attacks | same (some studies disagree; the text says "a little") |
| | 44 studies, 0.3 percent less electricity | same (a meta-analysis of 2017) |
| | morning light sets the body's clock | W: Light effects on circadian rhythm |
| | all-year daylight saving time: 171 fewer deaths on foot | W: Permanent time observation in the United States (Rutgers) |
| | doctors prefer standard time | same (American Academy of Sleep Medicine) |
| ancient diet | teeth form in childhood, bone is renewed, both hold traces of food | W: Isotope analysis in archaeology |
| | the share of seafood can be read from a skeleton | W: Stable isotope ratio |
| | burned seeds and hearths show plants | W: Paleoethnobotany |
| zoo | zoos pay for work in the wild | W: Zoo |
| | an okapi's range is far larger than an enclosure (3 to 13 km²) | W: Okapi |
| lamps | moths and light, sleep, lost stars | W: Light pollution |
| visitors | rents, crowding | W: Overtourism |
| uniforms, poems | opinion and memory; the people are invented | |

## Confirmed on pages opened again (+) or for the first time

- **The Pump on Broad Street.** + W: 1854 Broad Street cholera outbreak: 127 dead in three days, more than 300 by
  10 September, handle removed on the 8th, no cholera among the brewery's men, three quarters of the residents gone.
- **The Diagram.** + W: Florence Nightingale: 4,077 deaths in the first winter, ten times as many from disease as from
  wounds, sewers and ventilation in March 1855. The colors, the areas and the copy sent to the Queen in 1858:
  Commons, File:Nightingale-mortality.jpg. Elected 1858: W: Royal Statistical Society (W: Florence Nightingale says 1859).
- **Storage Locker.** + W: Vivian Maier: 2007 auction for unpaid storage, a book on Portage Park, about 30,000
  negatives, 40 years as a nanny, the death notice of April 2009.
- **Where the Holes Weren't.** + W: Abraham Wald, Survivorship bias. The advice about engines is still told only "as the
  story is usually told".
- **The Moon's Hidden Side.** + W: Tidal locking (all 19 large round moons; 2.3 milliseconds a century), Moon (17
  microseconds a year), Far side of the Moon (1959).
- **The Number That Was Nothing.** + W: 0: the Babylonian gap and two slanted wedges, never a number; "How can not being
  be?"; Brahmagupta, seventh century; to Europe through Arabic scholars.
- **Bubbles of Old Air.** + W: Ice core. **Scrubbing the Centuries.** + W: Restoration of the Sistine Chapel frescoes
  (the ceiling was finished in 1989; glue applied "to revive the colours"; Beck's wash of glue and carbon black).
- **Seven Years of Silence.** W: Apprenticeship (from ten to fifteen years of age, food and lodging, a contract with the
  parents). The clause on secrets, left open in `fact-scenes.md`: search summary of a Swansea University study, 71 of
  75 English indentures of 1250 to 1500 bind the apprentice to keep the master's secrets. Seven years was usual, not fixed.
- **Ozymandias.** W: Ozymandias, 1818; the wording is that of a later edition ("shatter'd", "Near them on the sand").
- **What Is Ours.** W: Enchiridion of Epictetus: "some depend upon ourselves, others do not".
- **Life at the Vents.** W: Hydrothermal vent (1977, Galápagos Rift). That the deep seafloor was thought of as a desert:
  search summary (whoi.edu, npr.org).
- **Corn with Beans.** W: Intercropping; Land equivalent ratio (its example: each crop yields less than alone, and
  the mixture still saves land). **Sealed Cones.** W: Serotiny; Pinus contorta. **Trees on Request.** W: Urban heat island.
  **Laundry at Midnight.** W: Peak demand. **The Pumpkin Patch at Night.** W: Squash bee. **The New Manager.** W: Regression toward the mean. **Phones at Night.** W: Digital media use and mental health ("causality
  remains unclear"). **Salt Roads.** W: Via Salaria. **Heat as a Fluid.** W: Caloric theory.
- Spot checks of earlier notes, all in agreement: Blue Seaweed, One Cathedral, Kober's Grid, Island Glass, Io Is Late,
  The Planet That Was Not There, Words for Wheels, Dinosaur Colors, Word-Cross.

## Explanations and notes

Two explanations quoted words that their passage does not have ("quiet hinge on which math turns"; "has not yet"). About
60 notes on wrong options of the ten older passages said nothing ("Memory is not the sense.") and now give the
reason. Wrong options that nobody would choose were replaced ("fills a suitcase", "lost its paint", "listing the safety
steps a driller must follow on the ice"). Two right answers were reworded: the main idea of Seven Years of Silence
broke off ("not just supplying cheap labor"), and that of What Is Ours said "less painful", which its last lines dispute.

## Rests on memory

That salting was a main way to keep food before refrigeration; that varnish yellows and hides a painting's colors
(Under the Varnish); that strings strain an old violin (The Violin in the Case).

## Not done

- The new pairs were written and checked by the same person. They need a blind reader.
- thenation.com and vivianmaier.com could not be opened.
