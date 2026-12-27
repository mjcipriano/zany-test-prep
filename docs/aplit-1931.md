# AP English Literature: texts of 1931, for January 2027

Works first published in 1931 leave copyright in the United States on 1 January 2027 (95 years, counted to the end
of the year). Until that day none of them goes into the app or into the repository, the free online copies included.
This list says which to take first. Written 27 December 2026 from web searches; where a line says "not confirmed", it
was not.

Two rules of the course apply: no author more than twice (Woolf, Shakespeare are full; Faulkner, Hughes, Fitzgerald
and Stevens have one each), and texts are cut by script from a named file (`tools/audit/extract_lit_texts.py`).

## Ranked

| # | Work | Why it suits the exam | The 1931 text | Where a clean text may appear |
|---|---|---|---|---|
| 1 | Thornton Wilder, *The Long Christmas Dinner* | One act, one table, ninety years passing in a single scene. Structure and time are the subject, and the course has only two plays from after 1910, *Trifles* and *Saint Joan* | *The Long Christmas Dinner and Other Plays in One Act*, Coward-McCann, New York, and Yale University Press, 1931 (a November 1931 date is best supported) | No transcription found. Library scans, then our own proofreading. Do not take an acting edition: it may be revised |
| 2 | F. Scott Fitzgerald, "Babylon Revisited" | A father who reports his own recovery, and a reader who has to decide how far to believe him | *The Saturday Evening Post*, 21 February 1931. The version in most books is the revised one of *Taps at Reveille* (1935), which stays in copyright until 2031 | Standard Ebooks already has a Fitzgerald collection and may add it. Check that its source is the magazine |
| 3 | William Faulkner, "That Evening Sun" | A child tells what he does not understand. Plain on the surface, hard underneath | Two 1931 texts, and they differ: *American Mercury*, March 1931, as "That Evening Sun Go Down", with changes asked for by Mencken; and *These 13* (1931), revised. Prefer *These 13* | Standard Ebooks or Project Gutenberg, not yet. Racial slurs run all through it: read the whole story first and cut an excerpt without them, or leave it |
| 4 | George S. Schuyler, *Black No More* | Satire at speed, by a Black author; the course has little comedy after Wilde | Macaulay, New York, 1931 | Ready now: `standardebooks/george-schuyler_black-no-more` and Project Gutenberg 68811, which treat it as free already (we have not seen the renewal search). Wait for January and the question goes away |
| 5 | E. E. Cummings, *ViVa* | Short poems that depend on where the line breaks | Horace Liveright, New York, 1931. A seller's listing puts "somewhere i have never travelled,gladly beyond" in this book; confirm it in the 1931 pages. Later editions reset the spacing | Project Gutenberg, perhaps. Needs a look on a phone: the spacing is the poem |
| 6 | Lynn Riggs, *Green Grow the Lilacs* | A Cherokee playwright, and the play behind *Oklahoma!*. Good for idiom and setting | Samuel French, New York, 1931 (the book carries 1930 and 1931 dates) | The New York Public Library lists a copy in its digital collections; no transcription found |
| 7 | Langston Hughes, "The Negro Mother" | A speaker who answers "Mother to Son", already in the course: a natural pair for comparison | *The Negro Mother and Other Dramatic Recitations*, Golden Stair Press, New York, 1931. *Dear Lovely Death* (Troutbeck Press, 1931) is the other book of that year | Standard Ebooks has a Hughes poetry collection and may extend it |
| 8 | Wallace Stevens, poems added to *Harmonium* in 1931 | "The Death of a Soldier" is twelve short lines with a whole argument in them | *Harmonium*, second edition, Knopf, 1931: fourteen poems added, three dropped. Some of the fourteen were printed earlier in magazines and may be free already | Not online yet as far as we found. Project Gutenberg 78743 is the first edition, 1923 (see below) |

## Not first choices

- **Pearl S. Buck, *The Good Earth* (1931).** Standard Ebooks has it prepared and says it will be free on 1 January 2027, so
  it is the easiest to get. The prose is simple and would suit the easy tier.
- **Virginia Woolf, *The Waves* (1931).** Standard Ebooks has a page for it with the same date, and Wikisource gives renewal
  R237015. The course already has two passages by Woolf, so it would replace one.
- **Eugene O'Neill, *Mourning Becomes Electra* (1931); Jessie Redmon Fauset, *The Chinaberry Tree* (Stokes, 1931).** Free on the same
  day. Fauset's novel is the better find for range; look for a transcription on Wikisource, which has a page for it.

O'Neill's *Beyond the Horizon* and *Anna Christie* are free now and in the GITenberg repositories, if another play is
wanted before January.

## Free already, for a later round

Read on gutenberg.org on 27 December 2026:

- **Wallace Stevens, *Harmonium* (1923): there.** Ebook 78743, released in May 2026, made from the first edition (Knopf, September
  1923: "The Silver Plough-Boy", which the second edition dropped, is in it, and "The Death of a Soldier" is not). It has the
  eight-part "Sunday Morning"; the course uses parts I and II of the five-part text of 1915.
- **Marianne Moore, *Observations* (1924): not there.** A search for Moore finds only *Poems* (1921), ebook 62833, which the course uses.

## In January, for each text

1. Check the date and the imprint against a catalog record or the title page, not against a later collection.
2. Check that the file was made from the 1931 printing. Fitzgerald (1935), Wilder (acting editions) and Cummings
   (later collected editions) are the traps.
3. A work by an author who died after 1955 is still protected in countries that count 70 years from the death. The app's
   rule is the United States rule; say so if the app is offered elsewhere.
4. Change `PUBLIC_DOMAIN_THROUGH` to 1931 in the new text module, "first published in 1930 or earlier" in the course
   introduction (`tools/content_gen/ap_exams2.py`) and in `docs/question-rules.md`, and the year in the tests.
5. Add the new sets at the end of `lit_reading4.py`, so that `text-43` to `text-61` keep their ids.
6. If the new texts are good, retire one or two of the five written for the app rather than keeping both.

## Sources (all by web search, 27 December 2026)

- 1931 works and the date: Duke's list as reported by https://www.mentalfloss.com/entertainment/books-movies-music-entering-public-domain-2027
  and https://en.wikipedia.org/wiki/2027_in_public_domain ; Duke's own 2027 page was not opened.
- Wilder: https://www.themorgan.org/printed-books/99934 , https://en.wikipedia.org/wiki/The_Long_Christmas_Dinner , https://thorntonwilder.com/the-long-christmas-dinner
- Fitzgerald: https://en.wikipedia.org/wiki/Babylon_Revisited , https://en.wikipedia.org/wiki/Taps_at_Reveille , https://www.enotes.com/topics/babylon-revisited/critical-overview (a study of the changes between 1931 and 1935)
- Faulkner: https://faulkner.iath.virginia.edu/shanti/node/248 , https://en.wikipedia.org/wiki/That_Evening_Sun
- Schuyler: https://standardebooks.org/ebooks/george-schuyler/black-no-more , https://www.gutenberg.org/ebooks/68811
- Cummings: https://www.nypl.org/research/research-catalog/bib/b13274639
- Riggs: https://en.wikipedia.org/wiki/Green_Grow_the_Lilacs_(play) , https://www.osfashland.org/en/artist-biographies/playwrights/lynn-riggs.aspx ,
  https://rp-digitalcollections.nypl.org/items/e1a36360-15a1-0136-13e5-0151e4e51e30
- Hughes: https://www.si.edu/es/object/negro-mother-and-other-dramatic-recitations:AAADCD_item_516 , https://modernamericanpoetry.org/node/54688
- Stevens: https://en.wikipedia.org/wiki/Harmonium_(poetry_collection)
- Buck and Woolf: https://standardebooks.org/ebooks/pearl-s-buck/the-good-earth , https://standardebooks.org/ebooks/virginia-woolf/the-waves ,
  https://en.wikisource.org/wiki/Author:Virginia_Woolf
- O'Neill and Fauset: https://en.wikipedia.org/wiki/Mourning_Becomes_Electra , https://en.wikisource.org/wiki/The_Chinaberry_Tree

The reasons in the second column and the warnings about slurs and about spacing are from knowledge of the works, not from a
source: read the 1931 text before deciding.
