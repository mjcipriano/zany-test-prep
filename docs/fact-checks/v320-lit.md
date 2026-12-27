# AP English Literature: the third list of texts (December 2026)

Nineteen texts, 228 questions: `lit_texts3.py` (14, public domain), `lit_original.py` (5, written for the app),
`lit_reading3.py` (poems) and `lit_reading4.py` (prose and drama). Sets `lit-43` to `lit-61`.

## How this was checked

- Dates: read on the pages named, 27 December 2026 (Wikipedia, and the title pages of the first editions on Project
  Gutenberg). Three details still rest on a search summary and are marked so in the table.
- Texts: extracted by `tools/audit/extract_lit_texts.py --third` from public GitHub repositories, each file at a fixed
  commit (`CREDITS[key]["source"]`). None was typed. The second list was rebuilt with the changed script and came out
  byte for byte the same.
- Rule: first published in 1930 or earlier is free in the United States in 2026 (sources in
  `dec16-lit-texts.md`, section 2). United States only.

## The fourteen public-domain texts

| Set | Text | Shown as | First publication | Checked at | File |
|---|---|---|---|---|---|
| 43 | Georgia Douglas Johnson, "Black Woman" | 1922 | *The Crisis*, October 1922, as "Motherhood", in a slightly different text; *Bronze* (1922), the text used | https://en.wikipedia.org/wiki/Georgia_Douglas_Johnson (*Bronze*, 1922). The printing in *The Crisis* as "Motherhood": search summary only (scalar.lehigh.edu) | Standard Ebooks |
| 45 | Anne Bradstreet, "The Author to Her Book" | 1678 | *Several Poems*, John Foster, Boston, 1678 (after her death) | https://en.wikipedia.org/wiki/Anne_Bradstreet (the 1678 book, printed after her death by John Foster). That this poem is in it: search summary only (rpo.library.utoronto.ca) | GITenberg 6854: Helen Campbell, *Anne Bradstreet and Her Time* (1891) |
| 46 | William Carlos Williams, "The Widow's Lament in Springtime" | 1921 | *Sour Grapes*, Four Seas Company, Boston, 1921 | https://en.wikipedia.org/wiki/Sour_Grapes_(poetry_collection) | Standard Ebooks |
| 48 | Wallace Stevens, "Sunday Morning", parts I and II | 1915 | *Poetry*, November 1915, in five parts | https://en.wikipedia.org/wiki/Sunday_Morning_(poem) | GITenberg 65807: *The New Poetry* (1917) |
| 49 | Marianne Moore, "The Fish" | 1918 | *The Egoist*, London, August 1918; *Poems* (1921), the text used | https://en.wikipedia.org/wiki/The_Fish_(poem) ; https://www.gutenberg.org/ebooks/62833 (Egoist Press, 1921) | GITenberg 62833 |
| 51 | Zitkala-Ša, "The Soft-Hearted Sioux" | 1901 | *Harper's Monthly*, March 1901; *American Indian Stories* (1921), the text used | https://en.wikipedia.org/wiki/Zitkala-Sa | Standard Ebooks |
| 52 | Anzia Yezierska, "The Lost 'Beautifulness'" | 1920 | *Hungry Hearts*, Houghton Mifflin, 1920. No earlier printing found | https://en.wikipedia.org/wiki/Hungry_Hearts_(short_story_collection) ; https://www.gutenberg.org/ebooks/41232 (copyright 1920) | GITenberg 41232 |
| 53 | Rabindranath Tagore, "The Postmaster" | 1918 | English: *Mashi and Other Stories*, Macmillan, 1918, "by various writers" | https://www.gutenberg.org/files/34757/34757-h/34757-h.htm | GITenberg 34757 |
| 54 | Zora Neale Hurston, "Sweat" | 1926 | *Fire!!*, November 1926, the only number | https://www.gutenberg.org/ebooks/71448 | GITenberg 71448: the magazine itself |
| 55 | Bernard Shaw, *Saint Joan*, scene V | 1924 | Acted in New York, 28 December 1923; printed 1924 | https://en.wikipedia.org/wiki/Saint_Joan_(play) ; https://www.gutenberg.org/ebooks/76323 (Brentano's, first printing June 1924) | Standard Ebooks |
| 57 | Jonathan Swift, *Gulliver's Travels*, II.7 | 1726 | Benjamin Motte, London, 28 October 1726 | https://en.wikipedia.org/wiki/Gulliver%27s_Travels | Standard Ebooks |
| 58 | Jean Toomer, "Fern" | 1922 | *The Little Review*, Autumn 1922; *Cane* (Boni & Liveright, 1923), the text used | https://www.gutenberg.org/ebooks/60093 (copyright 1923; it thanks *The Little Review* among others). The issue, Autumn 1922: search summary only (scalar.lehigh.edu) | Standard Ebooks |
| 59 | Virginia Woolf, *To the Lighthouse*, "The Window" 17 | 1927 | Hogarth Press, London, 5 May 1927; Harcourt, Brace, New York, 1927 | https://en.wikipedia.org/wiki/To_the_Lighthouse | Standard Ebooks |
| 61 | María Amparo Ruiz de Burton, *The Squatter and the Don*, chapter XXXI | 1885 | San Francisco, 1885, as by "C. Loyal" (title page) | https://www.gutenberg.org/ebooks/35538 and https://en.wikipedia.org/wiki/The_Squatter_and_the_Don | GITenberg 35538 |

Eleven of the fourteen date from 1901 to 1927. For range: a Native American, a South Asian, a Mexican American and three African
American writers, a Jewish immigrant, and the first texts between 1633 and 1813.

## Word for word against a second copy (27 December 2026)

Each excerpt was compared word by word, by script, with the text on gutenberg.org.

| Text | Compared with | Result |
|---|---|---|
| Bradstreet | 6854 (Campbell, 1891) | the same; no second edition there |
| Johnson | not on Gutenberg; not in *Caroling Dusk* (76889) or Kerlin's *Negro Poets* (60003) | one copy only (Standard Ebooks) |
| Williams | 35667, *Sour Grapes*, first edition | the same |
| Stevens | 65807 (1917) and 78743, *Harmonium* (1923) | the same in both; in the book they are parts I and VIII |
| Moore | 62833 | the same |
| Zitkala-Ša | 10376 | "teepee" for the book's "tepee", three times (Standard Ebooks' spelling) |
| Yezierska | 41232 | the same ("crêpe", with its accent) |
| Tagore | 34757, and 33525, *Stories from Tagore* (1918) | the same in *Mashi*. The other book drops "sort of" and rewrites the last sentence: "our foolish human nature! Its fond mistakes are persistent" |
| Hurston | 71448, the magazine | the same |
| Shaw | 76323 | "don't", "forever" for Shaw's "dont", "for ever" |
| Swift | 829 and 17157 | the same as 829. 17157, another early text, has small differences ("workman" for "workmen", "in return" for "in turn") |
| Toomer | 60093 | the same |
| Woolf | not on Gutenberg | one copy only (Standard Ebooks) |
| Ruiz de Burton | 35538 as served today | the same |

## Points to know

- **Stevens.** The set uses the five-part text of 1915, as reprinted in 1917. *Harmonium* has the same words. Its parts I and II are parts I and VIII of the 1923 poem. The title line says 1915.
- **Moore.** Printings divide the stanzas in different ways. Ours is the text of *Poems* (1921): eight stanzas of six lines,
  with their indentation kept.
- **Ruiz de Burton.** Wikipedia: a Californio author, "best known as the first female Mexican-American writer to be published in
  English"; the novel sets the Alamar family, owners of a large ranch near San Diego, against squatters, the courts and the railroad.
  All of chapter XXXI was read: Don Mariano and his son Victoriano are driving cattle over the mountains to the Colorado River,
  and Victoriano's legs trouble him for weeks afterward. The excerpt is 690 words and ends inside the paragraph of the "phantom battle",
  at a full stop.
- **Bradstreet.** The old spelling is kept. "Then" for "than" (lines 3 and 16) is explained in the first question.
- **Tagore.** One secondary source gives 1891 for the Bengali and 1911 for a first English version; not confirmed, so the
  title line gives the 1918 book.
- **Hurston, Toomer.** Both excerpts were cut so that no slur is in them. Hurston's has a beating reported in one
  sentence and a threat; Toomer's says of other men that they came for "the offering of their bodies".
- **Standard Ebooks** modernizes some spelling ("Softhearted", "heartthrob"). The title line keeps Zitkala-Ša's own title.
- "For an audience that knows Joan's history" (set 55): an answer note says that Joan was burned and later made a saint.
  Burned at Rouen, 30 May 1431; canonized 16 May 1920 (https://en.wikipedia.org/wiki/Canonization_of_Joan_of_Arc, read).

## The five written for the app

"Shallow End", "Picker", "Interpreter, Room 6" (free verse), "The Boat", "By the Line" (short fiction). The title line of each
says "Written for this app, 2026". People and places are invented. They make few claims about the world: Tucson and the
name Burlington are real; the newspaper's price and line length are invented, and the count of characters in "By the
Line" is recomputed in `test_lit3.py`. "Interpreter" does not name its language, so its claim about two words for
"growth" is about no real one.

## Wanted and not obtained

- Moore's *Observations* (1924): not on Gutenberg. *Harmonium* is (78743) and can be used.
- María Cristina Mena's magazine stories (1913 to 1916): not on Gutenberg.
- William Carlos Williams, already in the course, had a mother from Mayagüez, Puerto Rico
  (https://en.wikipedia.org/wiki/William_Carlos_Williams), so "no Latino author" was not quite exact.
- Katherine Anne Porter, *Flowering Judas* (1930): free, but no transcription found.
- Hurston's "Spunk" and "Drenched in Light": not found; "Sweat" was.
- An edition of Bradstreet's own book: only the poems printed inside Campbell's biography.
- Available and not used, for a later round: Wheatley's *Poems* (1773), Blake's *Songs*, Chesnutt's *The Wife of His Youth*, O'Neill's *Beyond
  the Horizon* and *Anna Christie*, Toomer's "November Cotton Flower", Tagore's *The Home and the World*, Rudolph Fisher, Mina Loy.
