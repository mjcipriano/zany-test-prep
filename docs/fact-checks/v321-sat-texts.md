# SAT texts: the review of December 2026 (`v321-sat-texts`)

All 296 `set:` pieces of the SAT (514 questions): 48 passages, 16 pairs, 232 short texts. The 48 passages and 13 of
the pairs are also on the ACT with the same wording. Log: `content/reviews/log/texts1.jsonl`.

## How

- **Blind.** All 514 questions were answered from a sheet without keys, in 15 batches, the answers of each batch written
  down before the next was opened. Agreement with the keys: 514 of 514. Then every explanation and every note was read.
- **Facts.** The notes of the earlier passes (`../fact-checks.md`, `fact-scenes.md`, `sat-*.md`) are cited where they hold
  the lookup. The brief said that the shared passages had never been checked; they had been, twice, through a
  reader that summarizes pages. This pass opened the raw text of the articles again on 28 December 2026 ("W:" = English
  Wikipedia), claim by claim, with abstracts on PubMed for the studies, and went after what those notes had left open.
- Only Wikipedia, Project Gutenberg and PubMed could be opened. Where another page was needed, the claim rests on the
  summary of a web search, and the log says `search`.

## Facts changed

| Text | Was | Now | Source |
|---|---|---|---|
| The Price of a Gift | a second mint, offered "for you nice people", raised tips by 23 percent | a piece of candy; the rise is about 21 percent. In the study the tips were 18.95% of the bill without candy, 19.59% with one piece, 21.62% with two and 22.99% with "one, then one more": rises of 3, 14 and 21 percent. The widely repeated "23 percent" is the tip itself. The words of the waiter are cut: only popular retellings have them | Strohmetz, Rind, Fisher and Lynn (2002), table as given by changingminds.org and by Goldstein: search summaries |
| Streaks | the corrected data showed a hot hand of "a few percentage points" | the original data showed signs of one; later studies suggest that only some players have it and that it is far smaller than fans imagine | W: Hot hand ("only a small subset of players", an effect that "tends to be small"; the 2018 reanalysis by Miller and Sanjurjo). No page gave the size for the original data |
| Switching Costs | invented figures: over a hundred experiments, several thousand children, an effect that vanished once income and schooling were counted | more than twenty thousand children; the effect could not be told from zero once unpublished studies were allowed for; early studies found the switch faster and with fewer mistakes | PubMed 34213379 (Lowe and others, 2021: 10,937 bilingual and 12,477 monolingual children, g = .08, and −.04 after correction for publication bias); PubMed 32914991; the early result (Bialystok 1999): search |
| A Meteorologist's Geology | Mesosaurus "a small freshwater reptile" | "a small reptile of shallow coastal waters" | W: Continental drift ("a nearshore marine reptile"); W: Mesosaurus (a slow swimmer that lived on the coast of an inland sea) |
| The Edge of the Map | sea monsters were added "less from belief than from a wish to decorate the unknown" | copied from books that passed for natural history; buyers liked a decorated sea | search: interviews with Chet Van Duzer, author of the book on the subject |
| Betty's Hook | "a team watching wild" crows saw them bend twigs | a team that had caught wild crows for a study saw them bend sticks | PubMed 27853622 and 26582537 (experiments with wild-caught birds) |
| Letters of Lead | early printers "went bankrupt with some regularity"; "many scholars" still prized handwritten books | Gutenberg himself ended up all but bankrupt; "some scholars" | W: Johannes Gutenberg ("effectively bankrupt"); Trithemius's praise of scribes, 1492: search |
| Blood That Will Not Freeze | proteins "unlike anything in warm-water species" | that their warm-water relatives lack | the same text derives them from an ordinary enzyme; W: Antifreeze protein; PubMed 9108060 |
| Sponges Under the Ice | the text gave no sign that food had been scarce, which the answer needs | the collapse let the algae grow on which seafloor life depends | PubMed 23850279 (Fillinger and others, 2013: "primary production", an "unprecedented flux of food") |
| Ships' Logs | each navy "trained its officers to use a fixed vocabulary, and tables survive" | within each navy the officers kept to a small set of terms, and historians have worked out how strong a wind each stood for | W: CLIWOC; W: Beaufort scale (no standard scale before 1805) |
| Pair on the minimum age | "most" teenagers wish they used the apps less "and cannot manage to" | in one national survey, nearly half say that they spend too much time on them | Pew Research Center, April 2025: 45 percent (search) |
| Pair on bag bans | "within a year of one city's ban" bags in drains and on the shore fell "by roughly half"; use fell "by far less" | San Jose, 2012: litter down by more than half in creeks, streets and storm drains; "by less" | search: city and advocacy pages give 89% (drains), 60% (creeks), 59% (streets); W: Plastic bag ban (trash-bag sales rise) |
| Pair on the four-day week | resignations "dropped by more than a third" in "trials across several countries" | "fewer people quit" | W: Four-day workweek; search (57 percent in the British trial, no figure for the others) |
| Pair on remote work | "studies" of new hires "who never met their colleagues" find slower skill growth | one study of software engineers: less feedback for those who sat apart | search: Emanuel, Harrington and Pallais, NBER 31880 |
| Pair on space | keeping people alive in space "has produced ... weather forecasting" | work done for space programs has improved it | W: Weather satellite (TIROS-1, 1960); W: NASA spin-off technologies |
| Pair on grades | schools without grades "report students taking harder courses ... and revising work" | in one experiment, children given comments alone did better on a later creative task than children given grades | search: Ruth Butler's studies of the 1980s; no page was found for the old claim |
| Pair on forest fires | seeds "which open only in heat" | cones of certain pines | W: Serotiny |

One slip was not about the world: in A Letter from the Camp the party arrived "a full week later than Father feared", which
cannot lie "between hope and worry". It is now a week sooner.

## Questions changed for other reasons

- **Stems that did not fit their text.** The Price of a Gift asked about "the second-to-last sentence" and meant the last.
  Two stems put words in quotation marks that the passage does not have (The Secret Ballot, "a mere matter of paper";
  a pair, "for everyone").
- **The 16 pairs** spoke of themselves from outside ("The bans do reduce litter, this author agrees"). Each text now
  speaks for itself, and 58 wrong options that nobody would choose ("the camera was an invention that affected how
  pictures were made") were replaced with misreadings of one text or the other.
- **22 passages**, most of them the oldest, had wrong options that could be thrown out unread ("comparing two competing
  modern digital mapping apps"): 108 replaced. About 240 notes were rewritten: those that said nothing ("No tying is meant."),
  and nine that quoted wording the passage no longer has. `tools/tests/test_passage_quotes.py` (from the review of the
  PSAT 8/9) now covers every passage and pair.

No key was wrong. Seven right answers were reworded because their passage had changed.

The SAT's lessons take passages by their place in the order of difficulty, so an edit of a few words could put another
test's passage into one and stop the build. `generate_content.py` now gives such a place to the nearest passage of the SAT's own.

## Confirmed on pages opened again

W: Octopus, Chromatophore, Cephalopod (The Color of Thought); Waggle dance, Karl von Frisch (book of 1927, "widespread
skepticism"); Fog collection; Sleep and memory, Glymphatic system; Library of Alexandria (Galen on the ships, 145 BC,
"declined gradually"); Kelp, Macrocystis, Sea otter; Lichen, Primary succession; River delta, Nile Delta, Aswan High Dam
(1970), Subsidence; Salt marsh, San Francisco Bay ("more than a third"); Secret ballot, Ballot Act 1872 ("unmanly and
cowardly"); Notothenioidei; Pencil, Graphite; Hummingbird (1,260 beats, 50 to 180 in torpor, 40 to 18 °C, less torpor with
more fat); Radiocarbon dating (5,700 years, about 50,000 at most); Flying buttress; Urban heat island (1.1 to 2.8 °C at
night); Call and response; Ship of Theseus (Hobbes's second ship); Hippocampus, New Caledonian crow (nine of ten); Tacoma
Narrows Bridge (July 1, 8-foot girders, 40 mph, about 11:00, flutter and not resonance); Alfred Wegener (6 January 1912,
the rotation of the Earth, 1930); Henrietta Swan Leavitt, Harvard Computers, Edwin Hubble; Tulip mania, Anne Goldgar;
History of wolves in Yellowstone, Trophic cascade; De-extinction, Colossal Biosciences ($435 million raised); Budget of
NASA (0.35 percent; people guess 6 to 20); Repatriation; Gig worker; Traffic collision (human factors in 93 percent).

PubMed: song learning and dialects of white-crowned sparrows (11078530, 19846451, 11831670); torpor and fat in
hummingbirds (34866575, 12905125); antifreeze and trypsinogen (9108060); London taxi drivers (17024677, 22169537);
the Seattle school study, 34 minutes and 4.5 percent (30547089).

For short texts whose notes said "not looked up": W: Condorcet's jury theorem, Observer effect (a thermometer changes what
it measures), Mudcrack, Precedent, Factor of safety, Law of demand, Truth to materials, Tube map, Roundabout, Nyctinasty,
Archaeoacoustics, Brainstorming, Cover crop, Rail freight transport, Transdermal patch, and the origins of piano,
kindergarten and pajamas.

The poems of Donne, Herbert, Shakespeare, Whitman, Keats, Frost and Robinson were compared word for word with Project
Gutenberg files (66619 The Oxford Book of English Verse, 1041, 1322, 29345, 313). They agree. Keats's sonnet has "full garners"
in the Oxford Book, the text used, and "rich garners" in The Golden Treasury (19221).

## Rests on a search summary

A scribe needing a year for a long book; the trill at the end of a sparrow's song as the part that varies; urchins in barrens
living for decades on little food; naturalists taking a torpid hummingbird for dead (Alexander Wilson's description); mixed
glass being worth little; the copying-machine study behind "a reason, even a flimsy one"; injuries and sales on streets with
protected lanes; zoo visitors months later; critics of the telephone; pianists expected to play from memory; a satellite part
cut from 1,454 to 500 grams.

## Not done

- The options and notes written in this pass were read again by their author only. They need a blind reader.
- arxiv.org, ecommons.cornell.edu, changingminds.org and smithsonianmag.com could not be opened, so the tipping table and the
  size of the hot hand in the original data were not read at their source.
