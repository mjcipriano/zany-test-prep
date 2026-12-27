# AP English Literature: the third list of texts (December 2026)

Eighteen texts, 216 questions: `lit_texts3.py` (13, public domain), `lit_original.py` (5, written for the app),
`lit_reading3.py` (poems) and `lit_reading4.py` (prose and drama). Sets `lit-43` to `lit-60`.

## How this was checked

- Dates: web search on 27 December 2026. The pages themselves did not open from this session (every host outside
  GitHub was refused), so each date rests on what the search tool reported from the page named. That is weaker than
  the second list, whose pages were opened.
- Texts: extracted by `tools/audit/extract_lit_texts.py --third` from public GitHub repositories, each file at a fixed
  commit (`CREDITS[key]["source"]`). None was typed. The second list was rebuilt with the changed script and came out
  byte for byte the same.
- Rule: first published in 1930 or earlier is free in the United States in 2026 (sources in
  `dec16-lit-texts.md`, section 2). United States only.

## The thirteen public-domain texts

| Set | Text | Shown as | First publication | Read at | File |
|---|---|---|---|---|---|
| 43 | Georgia Douglas Johnson, "Black Woman" | 1922 | *The Crisis*, October 1922, as "Motherhood", in a slightly different text; *Bronze* (1922), the text used | https://scalar.lehigh.edu/african-american-poetry-a-digital-anthology/editors-note-on-georgia-douglas-johnson-black-woman--motherhood | Standard Ebooks |
| 45 | Anne Bradstreet, "The Author to Her Book" | 1678 | *Several Poems*, John Foster, Boston, 1678 (after her death) | https://rpo.library.utoronto.ca/content/author-her-book | GITenberg 6854: Helen Campbell, *Anne Bradstreet and Her Time* (1891) |
| 46 | William Carlos Williams, "The Widow's Lament in Springtime" | 1921 | *Sour Grapes*, Four Seas Company, Boston, 1921 | https://www.ebsco.com/research-starters/literature-and-writing/widows-lament-springtime-william-carlos-williams | Standard Ebooks |
| 48 | Wallace Stevens, "Sunday Morning", parts I and II | 1915 | *Poetry*, November 1915, in five parts | https://rpo.library.utoronto.ca/content/sunday-morning | GITenberg 65807: *The New Poetry* (1917) |
| 49 | Marianne Moore, "The Fish" | 1918 | *The Egoist*, London, August 1918; *Poems* (1921), the text used | https://en.wikipedia.org/wiki/The_Fish_(poem) | GITenberg 62833 |
| 51 | Zitkala-Ša, "The Soft-Hearted Sioux" | 1901 | *Harper's Monthly*, March 1901; *American Indian Stories* (1921), the text used | https://libcat.library.tamu.edu/Record/in00000573571/Description | Standard Ebooks |
| 52 | Anzia Yezierska, "The Lost 'Beautifulness'" | 1920 | *Hungry Hearts*, Houghton Mifflin, 1920. No earlier printing found | https://en.wikipedia.org/wiki/Hungry_Hearts_(short_story_collection) | GITenberg 41232 |
| 53 | Rabindranath Tagore, "The Postmaster" | 1918 | English: *Mashi and Other Stories*, Macmillan, 1918, "by various writers" | https://www.gutenberg.org/files/34757/34757-h/34757-h.htm | GITenberg 34757 |
| 54 | Zora Neale Hurston, "Sweat" | 1926 | *Fire!!*, November 1926, the only number | https://scalar.lehigh.edu/african-american-poetry-a-digital-anthology/editors-note-zora-neale-hurstons-sweat-1926 | GITenberg 71448: the magazine itself |
| 55 | Bernard Shaw, *Saint Joan*, scene V | 1924 | Acted in New York, 28 December 1923; printed 1924 | https://en.wikipedia.org/wiki/Saint_Joan_(play) | Standard Ebooks |
| 57 | Jonathan Swift, *Gulliver's Travels*, II.7 | 1726 | Benjamin Motte, London, 28 October 1726 | https://en.wikipedia.org/wiki/Gulliver%27s_Travels | Standard Ebooks |
| 58 | Jean Toomer, "Fern" | 1922 | *The Little Review*, Autumn 1922; *Cane* (Boni & Liveright, 1923), the text used | https://scalar.lehigh.edu/jean-toomers-cane-1923/fern | Standard Ebooks |
| 59 | Virginia Woolf, *To the Lighthouse*, "The Window" 17 | 1927 | Hogarth Press, London, 5 May 1927; Harcourt, Brace, New York, 1927 | https://en.wikipedia.org/wiki/To_the_Lighthouse | Standard Ebooks |

Eleven of the thirteen date from 1901 to 1927. For range: a Native American, a South Asian and three African American
writers, a Jewish immigrant, and the first texts between 1633 and 1813.

## Points to know

- **Stevens.** The set uses the five-part text of 1915, as reprinted in 1917, because no repository we can read holds
  *Harmonium*. Its parts I and II are parts I and VIII of the 1923 poem. The title line says 1915.
- **Moore.** Printings divide the stanzas in different ways. Ours is the text of *Poems* (1921): eight stanzas of six lines,
  with their indentation kept.
- **Bradstreet.** The old spelling is kept. "Then" for "than" (lines 3 and 16) is explained in the first question.
- **Tagore.** One secondary source gives 1891 for the Bengali and 1911 for a first English version; not confirmed, so the
  title line gives the 1918 book.
- **Hurston, Toomer.** Both excerpts were cut so that no slur is in them. Hurston's has a beating reported in one
  sentence and a threat; Toomer's says of other men that they came for "the offering of their bodies".
- **Standard Ebooks** modernizes some spelling ("Softhearted", "heartthrob"). The title line keeps Zitkala-Ša's own title.
- "For an audience that knows Joan's history" (set 55): an answer note says that Joan was burned and later made a saint.
  Burned at Rouen, 30 May 1431; canonized 16 May 1920 (https://en.wikipedia.org/wiki/Canonization_of_Joan_of_Arc, by search).

## The five written for the app

"Shallow End", "Picker", "Interpreter, Room 6" (free verse), "The Boat", "By the Line" (short fiction). The title line of each
says "Written for this app, 2026". People and places are invented. They make few claims about the world: Tucson and the
name Burlington are real; the newspaper's price and line length are invented, and the count of characters in "By the
Line" is recomputed in `test_lit3.py`. "Interpreter" does not name its language, so its claim about two words for
"growth" is about no real one.

## Wanted and not obtained

- *Harmonium* (1923) and Moore's *Observations* (1924): not in the repositories we can read. Project Gutenberg lists a *Harmonium*
  (78743), but gutenberg.org is refused here.
- María Cristina Mena's magazine stories: no transcription found. The course still has no Latino author.
- Katherine Anne Porter, *Flowering Judas* (1930): free, but no transcription found.
- Hurston's "Spunk" and "Drenched in Light": not found; "Sweat" was.
- An edition of Bradstreet's own book: only the poems printed inside Campbell's biography.
- Available and not used, for a later round: Wheatley's *Poems* (1773), Blake's *Songs*, Chesnutt's *The Wife of His Youth*, O'Neill's *Beyond
  the Horizon* and *Anna Christie*, Toomer's "November Cotton Flower", Tagore's *The Home and the World*, Rudolph Fisher, Mina Loy.
