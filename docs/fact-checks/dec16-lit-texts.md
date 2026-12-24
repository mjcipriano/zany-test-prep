# AP Lit: second batch of texts and question sets (working record)

Second agent on this task; the first was cut off and left no report. This file is appended
to after every unit of work. Nothing here is committed.

## 1. What the first agent left, and the audit of it (16 Dec 2026)

Uncommitted: `tools/audit/extract_lit_texts.py` (extended: `FILES2`, `se_lines`, `second_batch`,
`--fetch`, `--new`) and `tools/content_gen/lit_texts2.py` (24 texts plus `CREDITS` and
`PUBLIC_DOMAIN_THROUGH = 1930`). No question sets; `lit_gen.py` untouched. Working files in
`/home/claude/work/lit2/run/` (the 22 downloaded sources plus the first batch's).

Checks made:

- **Reproducible.** `python3 extract_lit_texts.py --new` in `lit2/run` writes a file identical to
  `lit_texts2.py` (diff empty).
- **First batch untouched.** The same script still rebuilds `lit_texts.py` byte for byte, and
  `git status` shows `lit_texts.py`, `lit_reading.py` unmodified.
- **Sources are what the script says.** All 22 `FILES2` addresses were downloaded again with curl
  and compared by SHA-256 with the copies in `lit2/run`: 22 of 22 identical. Two more texts
  (Rossetti, Herbert) come from the first batch's `obev.txt` (Oxford Book of English Verse, 1900).
- **Verbatim, with these recorded normalisations only:** line wrapping, quotation marks, dashes,
  italic markers (as in the first batch); a rejoined wrapped line in Millay; school-edition line
  numbers and "deg." note marks stripped from Browning; Dickinson `, —` closed to `,—`; Hopkins's
  first word un-capitalised from the edition's display capitals (`MÁRGARÉT` to `Márgarét`),
  stress marks kept; and ONE emendation: Project Gutenberg's transcription of "Mother to Son"
  has the typo `a-cimbin’`, corrected to `a-climbin’` (the poem's own line 19 has `climbin’`).
  All are in the script, with comments. Standard Ebooks texts carry that project's light
  spelling modernisation (e.g. "mama"); they are verbatim to the Standard Ebooks edition.
- **Bounds.** Every poem is complete (Preludes: all four parts). Prose passages are 446 to 778
  words; each is a continuous scene, cut at paragraph or speech ends. All were read in full.
  Kept all 24.
- **Authors.** No author more than twice in the course: Shakespeare twice (Sonnet 73, Macbeth);
  everyone else once (T. S. Eliot and George Eliot are different people).

## 2. The public-domain rule and its source

United States, checked 16 Dec 2026:

- Duke Center for the Study of the Public Domain, "Public Domain Day 2026"
  (https://cspd.law.duke.edu/publicdomainday/2026, redirected from web.law.duke.edu/cspd/...):
  works from 1930 entered the US public domain on 1 January 2026 (95-year term for works
  published before 1978); the page names Faulkner's *As I Lay Dying* first in its book list.
- Cornell University Library, "Copyright Term and the Public Domain"
  (https://guides.library.cornell.edu/copyright/publicdomain): works first published in the US
  "Before 1931": in the public domain due to copyright expiration; works first published abroad
  before 1931: in the public domain (one special case, non-English works 1909-78 in the Ninth
  Circuit, which touches none of these texts: the one translation used was published in
  English in 1910).

So the rule in 2026 is **first published in 1930 or earlier** (not "before 1929", which is what
`docs/question-rules.md` section 6, the course intro in `ap_exams2.py` and
`test_batch3.py::test_every_text_is_old_enough...` still say; those were right in 2024).
The latest text here is Faulkner (1930); the next latest Larsen (1928). A translation has its
own term: Sharp's *A Doll's House* is of 1910. US rule only. Where the term is the
author's life plus 70 years, an author who died in 1956 or later is still protected in 2026: of the new
authors that is seven (Hemingway d. 1961, Faulkner 1962, Frost 1963, Du Bois 1963, Larsen 1964, T. S. Eliot
1965, Hughes 1967; death years from memory, not checked against a source). **If the app is offered outside
the United States this is a question for the owner.** I did not check any other country's rule.

## 3. The 24 texts (final; set ids as built by lit_gen, in the order of lit_reading2.py)

"Source repository" is under https://raw.githubusercontent.com/ (full file address in `FILES2` of the extract
script and in `CREDITS[key]['source']`). "Date read on" is the page I fetched on 16 Dec 2026 and on which the
first-publication date stands (`CREDITS[key]['checked']`). L/S = questions of the set's 12 whose right answer
is the longest / the shortest choice.

| Set | key | Author | Title | Year shown | First publication, as recorded | Source repository | Date read on | Tier | Kind | Words | L/S |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lit-19 | mother | Langston Hughes | Mother to Son | 1922 | The Crisis, 1922; collected in The Weary Blues (Knopf, 1926), the text used | GITenberg/The-weary-blues_74745 | https://en.wikipedia.org/wiki/Mother_to_Son | easy | poem | 99 | 2/2 |
| lit-20 | uphill | Christina Rossetti | Up-Hill | 1862 | Goblin Market and Other Poems (Macmillan, 1862); an earlier magazine printing of 1861 is reported but was not confirmed. Text from The Oxford Book of English Verse (1900) | GITenberg/The-Oxford-Book-of-English-Verse (obev.txt, first batch) | https://en.wikipedia.org/wiki/Goblin_Market_and_Other_Poems | easy | poem | 120 | 3/2 |
| lit-21 | road | Robert Frost | The Road Not Taken | 1915 | The Atlantic Monthly, August 1915; Mountain Interval (Holt, 1916), the text used | GITenberg/Mountain-Interval_29345 | https://en.wikipedia.org/wiki/The_Road_Not_Taken | easy | poem | 144 | 3/2 |
| lit-22 | mustdie | Claude McKay | If We Must Die | 1919 | The Liberator, July 1919; Harlem Shadows (Harcourt, Brace, 1922), the text used | GITenberg/Harlem-Shadows-The-Poems-of-Claude-McKay_64989 | https://en.wikipedia.org/wiki/If_We_Must_Die | easy | poem | 115 | 3/2 |
| lit-23 | reed | Charlotte Brontë | Jane Eyre | 1847 | Smith, Elder & Co., London, October 1847 (as by “Currer Bell”) | standardebooks/charlotte-bronte_jane-eyre | https://en.wikipedia.org/wiki/Jane_Eyre | easy | prose | 645 | 3/3 |
| lit-24 | garden | Willa Cather | My Ántonia | 1918 | Houghton Mifflin, Boston, 1918 | standardebooks/willa-cather_my-antonia | https://en.wikipedia.org/wiki/My_%C3%81ntonia | easy | prose | 688 | 3/2 |
| lit-25 | landfree | Sui Sin Far (Edith Maude Eaton) | “In the Land of the Free” | 1909 | First published 1909 (reported as The Independent, 2 September 1909; the magazine was not confirmed); Mrs. Spring Fragrance (A. C. McClurg, Chicago, 1912), the text used | GITenberg/Mrs-Spring-Fragrance_62940 | https://ebsco.com/research-starters/literature-and-writing/land-free-sui-sin-far | easy | prose | 653 | 3/2 |
| lit-26 | doll | Henrik Ibsen, translated by R. Farquharson Sharp | A Doll’s House | 1910 | Play: Copenhagen, December 1879. This translation: A Doll’s House and Two Other Plays, Everyman’s Library (J. M. Dent, London, and E. P. Dutton, New York, no. 494, 1910; the Internet Archive scan that Standard Ebooks used, archive.org/details/dollshousetwooth00ibseuoft, is a printing dated [1911]) | standardebooks/henrik-ibsen_a-dolls-house_r-farquharson-sharp | https://ca.biblio.com/book/dolls-house-two-other-plays-everymans/d/1404747705 | easy | drama | 699 | 3/2 |
| lit-27 | bird | Emily Dickinson | “A bird came down the walk” | 1891 | Poems: Second Series, ed. T. W. Higginson and Mabel Loomis Todd (Roberts Brothers, 1891), the text used | GITenberg/Poems-by-Emily-Dickinson-Three-Series-Complete_12242 | https://en.wikipedia.org/wiki/A_Bird_came_down_the_Walk | medium | poem | 107 | 3/2 |
| lit-28 | dulce | Wilfred Owen | Dulce et Decorum Est | 1920 | Poems, ed. Siegfried Sassoon (Chatto & Windus, 1920); drafted October 1917, revised early 1918 | standardebooks/wilfred-owen_poetry | https://en.wikipedia.org/wiki/Dulce_et_Decorum_est | medium | poem | 217 | 3/3 |
| lit-29 | lips | Edna St. Vincent Millay | “What lips my lips have kissed” | 1920 | Vanity Fair, November 1920; The Harp-Weaver and Other Poems (Harper, 1923), the text used | GITenberg/The-harp-weaver-and-other-poems_59474 | https://rpo.library.utoronto.ca/content/sonnets-1923 | medium | poem | 117 | 3/3 |
| lit-30 | marvel | Countee Cullen | Yet Do I Marvel | 1925 | Color (Harper & Brothers, 1925) | GITenberg/Color_70543 | https://en.wikipedia.org/wiki/Countee_Cullen | medium | poem | 100 | 3/2 |
| lit-31 | wallpaper | Charlotte Perkins Gilman | “The Yellow Wallpaper” | 1892 | The New England Magazine, January 1892 | GITenberg/The-Yellow-Wallpaper_1952 | https://en.wikipedia.org/wiki/The_Yellow_Wallpaper | medium | prose | 664 | 3/2 |
| lit-32 | catrain | Ernest Hemingway | “Cat in the Rain” | 1925 | In Our Time (Boni & Liveright, New York, 1925) | standardebooks/ernest-hemingway_short-fiction | https://en.wikipedia.org/wiki/Cat_in_the_Rain | medium | prose | 657 | 3/3 |
| lit-33 | gatsby | F. Scott Fitzgerald | The Great Gatsby | 1925 | Charles Scribner’s Sons, New York, April 1925 | GITenberg/The-Great-Gatsby_64317 | https://en.wikipedia.org/wiki/The_Great_Gatsby | medium | prose | 587 | 3/3 |
| lit-34 | john | W. E. B. Du Bois | “Of the Coming of John,” The Souls of Black Folk | 1903 | The Souls of Black Folk (A. C. McClurg, Chicago, 1903), chapter XIII | standardebooks/w-e-b-du-bois_the-souls-of-black-folk | https://en.wikipedia.org/wiki/The_Souls_of_Black_Folk | medium | prose | 778 | 4/2 |
| lit-35 | preludes | T. S. Eliot | Preludes | 1917 | Prufrock and Other Observations (1917); an earlier printing of two parts in Blast (1915) is reported but was not confirmed | standardebooks/t-s-eliot_poetry | https://en.wikipedia.org/wiki/Prufrock_and_Other_Observations | hard | poem | 310 | 3/3 |
| lit-36 | margaret | Gerard Manley Hopkins | Spring and Fall | 1918 | Poems of Gerard Manley Hopkins, ed. Robert Bridges (Humphrey Milford, 1918), the text used; its note 31 dates the poem "Lydiate, Lancashire, Sept. 7, 1880" | GITenberg/Poems-of-Gerard-Manley-HopkinsNow-First-Published_22403 | https://en.wikipedia.org/wiki/Gerard_Manley_Hopkins | hard | poem | 94 | 3/3 |
| lit-37 | duchess | Robert Browning | My Last Duchess | 1842 | Dramatic Lyrics (Bells and Pomegranates, no. III; Moxon, 1842) | GITenberg/Browning-s-Shorter-Poems_16376 | https://en.wikipedia.org/wiki/My_Last_Duchess | hard | poem | 445 | 2/3 |
| lit-38 | pulley | George Herbert | The Pulley | 1633 | The Temple (Cambridge, 1633). Text from The Oxford Book of English Verse (1900) | GITenberg/The-Oxford-Book-of-English-Verse (obev.txt, first batch) | https://en.wikipedia.org/wiki/George_Herbert | hard | poem | 137 | 3/2 |
| lit-39 | dalloway | Virginia Woolf | Mrs. Dalloway | 1925 | Hogarth Press, London, and Harcourt, Brace, New York, May 1925 | standardebooks/virginia-woolf_mrs-dalloway | https://en.wikipedia.org/wiki/Mrs_Dalloway | hard | prose | 523 | 3/2 |
| lit-40 | darl | William Faulkner | As I Lay Dying | 1930 | Jonathan Cape and Harrison Smith, New York, October 1930; public domain in the United States since 1 January 2026 | standardebooks/william-faulkner_as-i-lay-dying | https://cspd.law.duke.edu/publicdomainday/2026 | hard | prose | 446 | 3/3 |
| lit-41 | macbeth | William Shakespeare | Macbeth | 1623 | First Folio, London, 1623; written about 1606 | standardebooks/william-shakespeare_macbeth | https://en.wikipedia.org/wiki/Macbeth | hard | drama | 532 | 3/2 |
| lit-42 | helga | Nella Larsen | Quicksand | 1928 | New York, 1928 (publisher reported as Alfred A. Knopf; not confirmed) | standardebooks/nella-larsen_quicksand | https://en.wikipedia.org/wiki/Quicksand_(Larsen_novel) | hard | prose | 637 | 4/2 |

Public-domain basis for every row: first published in 1930 or earlier (section 2). Project Gutenberg and
Standard Ebooks each publish only works they have cleared as US public domain, and Standard Ebooks dedicates
its own transcription work to the public domain (CC0).

### Dates: what was and was not confirmed

The first agent recorded a "checked" address for each date. Two that I opened did not contain the date
(the Poetry Foundation page for "Mother to Son" gives only a 2002 collected edition; the Standard Ebooks page
for A Doll's House gives no year for the translation), and britannica.com, cited for eight texts, is blocked
to the fetch tool here, so those could not have been read that way. I therefore re-checked all 24 and replaced
every `checked` address with the page I actually read. Confirmed there: all 24 years shown to students.
Details that I could NOT confirm, and how the record now reads:

- Rossetti, "Up-Hill": the 1861 magazine printing was not confirmed, so the year shown is now **1862**
  (Goblin Market and Other Poems, which the Wikipedia page lists as containing "Up-hill").
- Eliot, "Preludes": Prufrock and Other Observations (1917) confirmed; the 1915 printing of two parts in
  Blast not confirmed (not shown to students).
- Sui Sin Far: "first published 1909" confirmed (EBSCO research starter); that it was The Independent of
  2 September not confirmed; the collection Mrs. Spring Fragrance (McClurg, 1912) is the text used.
- Ibsen, tr. Sharp: Everyman's Library no. 494; a bookseller's listing calls a later printing "a reprint of
  the 1910 issuance"; the Internet Archive scan Standard Ebooks worked from is dated "[1911]". Either year is
  before 1931. Year shown: 1910.
- Hopkins: written 1880 is from the 1918 edition's own note 31 ("Lydiate, Lancashire, Sept. 7, 1880"), which
  is in the source file; 1918 edition confirmed on Wikipedia.
- Larsen: 1928 confirmed; the publisher's name (Knopf) not confirmed.
- Hughes: The Crisis, 1922 confirmed; the month (December) not confirmed and removed from the record.
- Most dates were read on Wikipedia pages (addresses in the table). The brief prefers Britannica and
  university pages; Britannica could not be fetched. Millay is from the University of Toronto's
  Representative Poetry Online; the rule itself is from Duke and Cornell.

## 4. Question sets: progress log (one line per finished, saved set)

- [done] 19 mother (Hughes), easy poem: 12 questions saved; quotations checked by litcheck2.py
- [done] 20 uphill (Rossetti), easy poem: 12 questions saved
- [done] 21 road (Frost), easy poem: 12 questions saved
- [done] 22 mustdie (McKay), easy poem: 12 questions saved
- [done] 31 reed (C. Brontë), easy prose: 12 questions saved
- [done] 32 garden (Cather), easy prose: 12 questions saved
- [done] 33 landfree (Sui Sin Far), easy prose: 12 questions saved
- [done] 34 doll (Ibsen/Sharp), easy drama: 12 questions saved. EASY TIER COMPLETE (4 poems, 4 prose)
- (lit_gen.py now uses both lists; tools/tests/test_lit2.py written: 10 of 12 tests pass, the other 2 wait for medium and hard)
- [done] 23 bird (Dickinson), medium poem: 12 questions saved
- [done] 24 dulce (Owen), medium poem: 12 questions saved
- [done] 25 lips (Millay), medium poem: 12 questions saved
- [done] 26 marvel (Cullen), medium poem: 12 questions saved
- [done] 35 wallpaper (Gilman), medium prose: 12 questions saved
- [done] 36 catrain (Hemingway), medium prose: 12 questions saved
- [done] 37 gatsby (Fitzgerald), medium prose: 12 questions saved
- [done] 38 john (Du Bois), medium prose: 12 questions saved. MEDIUM TIER COMPLETE (4 poems, 4 prose)
- [done] 27 preludes (T. S. Eliot), hard poem: 12 questions saved
- [done] 28 margaret (Hopkins), hard poem: 12 questions saved
- [done] 29 duchess (Browning), hard poem: 12 questions saved
- [done] 30 pulley (Herbert), hard poem: 12 questions saved. All 12 poems done.
- [done] 39 dalloway (Woolf), hard prose: 12 questions saved
- [done] 40 darl (Faulkner), hard prose: 12 questions saved
- [done] 41 macbeth (Shakespeare), hard drama: 12 questions saved
- [done] 42 helga (Larsen), hard prose: 12 questions saved. HARD TIER COMPLETE. All 24 sets (288 questions) written.
- [cold pass] easy tier: 96 questions re-answered from shuffled choices with no key (verify/blind2.py): 96 of 96 agree with the key
- [cold pass] medium tier: 96 of 96 agree with the key. Two questions changed after the re-read: Hemingway fn 'only when the wife passes the padrone' was false (the text also says 'She was suddenly disappointed'), rewritten to ask whose feelings are stated; Gilman 'basely ungrateful': the wrong answer 'mocking the idea that she owes him thanks' could be argued, replaced.
- [cold pass] hard tier: 96 of 96 agree with the key. Two answers tightened after the re-read: Woolf "has always
  carried a shadow of dread" claimed more than one memory supports, now "was mixed even then with foreboding";
  Macbeth wrong answer "thinks reputation the strongest reason" could be argued, now "the only thing at stake".

## 5. Result (16 Dec 2026)

**All 24 sets are written: 288 questions, 4 poems and 4 prose/drama passages in each tier.** Nothing is left
of the task's minimum. Not done: no texts beyond the 24 (the brief said "at least 24").

### Totals for the course

| | easy | medium | hard | all |
|---|---|---|---|---|
| poems | 7 | 7 | 7 | 21 |
| prose fiction and drama | 7 | 7 | 7 | 21 |

42 texts, 504 reading questions (first list 216, second list 288). Of the 21 prose sets, five are drama
(Wilde, Glaspell; Ibsen, Shakespeare's Macbeth; counted as "prose" kind as before). Authors: 41, Shakespeare twice.

### Length balance (measured by `/home/claude/work/litcheck2.py`, enforced by `tools/tests/test_lit2.py`)

- Second list (288 questions): right answer strictly the longest choice in 72 (0.250), strictly the shortest in
  57 (0.198). By tier: easy 0.240 / 0.177, medium 0.260 / 0.208, hard 0.250 / 0.208. No set has more than 4 of
  12 either way (per-set figures in the table above). Required: under 0.30 each.
- Both lists (504): 0.214 longest, 0.159 shortest.
- The validator on the generated course (all 792 questions, concept topics included): correct is longest 0.28;
  positions A 0.27, B 0.23, C 0.23, D 0.26.

### Quotations

Every string in curly quotation marks in every prompt, explanation and choice of the 288 questions occurs in
its text (whitespace-normalised, " / " for a line break, case-insensitive, trailing punctuation dropped):
0 misses. This is stricter than the first list's test (which skips quotations under three words and does not
look at the choices), and `test_lit2.py` enforces it. I wrote no quotation with an ellipsis.

### Cold re-answering

`verify/blind2.py show TIER` prints each question with its four choices shuffled and no key; I answered all 288
with the texts in mind and `check` compared my answers with the key: **288 of 288 agree.** Limits, stated
plainly: the same agent wrote and answered, minutes apart, so this catches slips and wrong keys but is weak
evidence against a second defensible answer. The re-read did change seven items:

1. Hemingway (fn): "The narrator reports a character's inner feeling directly only when the wife passes the
   padrone's desk" was false: the passage also says "She was suddenly disappointed." Rewritten to ask whose
   feelings are stated outright.
2. Gilman (fl): wrong answer "mocking the idea that she owes him thanks" could be argued; replaced.
3. Woolf (fc): right answer weakened from "has always carried" to "was mixed even then with".
4. Macbeth (fn): wrong answer "thinks reputation the strongest reason" could be argued; replaced.
5. Ibsen (fl): wrong answer "a servant changing employers" for "transferred" could be argued; replaced.
6. Owen (ps): wrong answer "the Latin is given more weight than the English" could be argued; replaced.
7. Dickinson (ps): wrong answer "a refrain" is the right answer of a first-list question; replaced
   (test `test_no_choice_is_another_question_s_right_answer`).

Questions a second reader should look at first, because the reading is standard but interpretive: Browning
"I gave commands" (keyed: she died by his orders), Frost stanza 4 (keyed: the claim sits uneasily with "really
about the same"), Cullen couplet (keyed: his acceptance is under strain), Hemingway padrone (keyed: regard she
does not get upstairs), Faulkner "single file" (keyed: together without being in touch).

### How the course uses the sets (a decision the coordinator should know about)

Appending the second list to the lessons made each reading lesson 28 questions, and `validate_content.py`
rejects a lesson of more than 25 (36 errors). So in `lit_gen.py`:

- `SETS = first list + second list` (set ids lit-1 to lit-18 unchanged; new ones lit-19 to lit-42);
- `TIERS` gives each reading lesson the first list's 12 questions, as now. The 18 reading-lesson files under
  `content/exams/aplit/questions/lit/` are byte-identical to HEAD after regeneration;
- `BANK[reading skill] = 16`: the second list's questions become each reading skill's practice bank (18 new
  bank files, 288 questions), and so also feed the practice test, which deals whole `passage-set:` sets.

`generate_content.py --exam aplit`: lessons 30, lesson questions 360, bank 432 (144 concept + 288 reading),
total 792. `validate_content.py --exam aplit`: all content checks passed. Regenerating under a different
`PYTHONHASHSEED` gives the same bank file (checked one by md5).

Known rough edge: the bank is filled by seeded random draws, so inside a bank file a text's four questions
for that skill are not in text order (the first list's are, in lessons). When the practice test deals a new
set, its questions therefore come skill by skill but not in passage order. Sorting a reading skill's bank
by family name in `Generator.build_bank` would fix it; that file is not mine to edit.

### Tests

New file `tools/tests/test_lit2.py`, 13 tests, all passing: first eighteen texts unchanged (sha256 over
`lit_texts.TEXTS`), credits complete and year <= 1930, each set shows its whole text and year, no text twice
and no author more than twice across both lists, passage and poem lengths, 4 poems and 4 passages per tier,
sets complete, every quotation in its text, length balance (< 0.30 overall, <= 4 of 12 per set), no choice
that is another question's right answer, the course uses both lists with the first in place, family names of
the first list unchanged, generated content holds every question exactly once.

`tools.tests.test_batch3.LiteratureTests`: 7 pass now, but only because `assets/content/aplit.bundle.json` has
not been rebuilt (I may not run `build_bundle.py`). After a rebuild
`test_the_bundle_keeps_each_text_together_and_uses_every_question_once` will fail and needs these changes:
`len(sets) == 42`; `written` must add `lit_reading2.SETS`; the per-lesson checks (`runs == 3`, 12 questions)
must look only at lesson questions (ids containing `-q`), since bank questions carry the same `lesson_id`
(ids containing `-b`). `test_every_text_is_old_enough...` asserts `year < 1929` for the first list only and
still passes; its comment ("published before 1929") is out of date.

Whole suite (`unittest discover`, 426 tests, 100 s): 1 failure,
`test_generate_and_bundle.ContentVersionLockTests.test_real_exams_are_locked_and_current` ("apes: content
changed; run build_bundle.py --bump"): another agent's exam and the coordinator's bundle step, not this task.
aplit will need the same bump.

### Files

- changed: `tools/audit/extract_lit_texts.py` (first agent's extension kept; I changed only the docstring's
  sources for the rule and each entry's `published`/`checked`, and Up-Hill's year), `tools/content_gen/lit_gen.py`
  (import of both lists, `SETS`, `_per_tier`, `TIERS`, `BANK`, docstring; the term tables untouched);
- new: `tools/content_gen/lit_texts2.py` (generated), `tools/content_gen/lit_reading2.py`,
  `tools/tests/test_lit2.py`; regenerated `content/exams/aplit/` (reading lessons unchanged, 18 new bank files;
  the concept lessons and banks also differ from HEAD because of the other agent's term-table edits);
- not touched: `lit_texts.py`, `lit_reading.py`, `test_batch3.py`, docs, `ap_exams2.py`, bundles. Nothing committed.
- working files: `/home/claude/work/lit2/run/` (sources), `/home/claude/work/litcheck2.py`,
  `(workspace) verify/blind2.py`, `(workspace) verify/lit2_suite.log`.

### For the coordinator

1. Rebuild the bundle and update `test_batch3.py` as described under Tests.
2. "Before 1929" is out of date in three places: `docs/question-rules.md` section 6 and section 7,
   the course intro in `ap_exams2.py::_lit`, and the comment in `test_batch3.py`. In 2026 the US rule is
   first published in 1930 or earlier (Duke, Cornell; section 2).
3. Sentence for the course intro and docs: "The reading questions cover 42 public-domain texts, 21 poems and
   21 passages of fiction or drama, from Shakespeare and Herbert to Hughes, Woolf, Hemingway and Faulkner;
   every one was first published in 1930 or earlier, because later writing is still in copyright in the
   United States, while the exam also draws on recent work."
   And for `docs/roadmap.md` (sizes, honestly): "Each reading lesson has 12 questions on three texts; four more
   texts per tier and kind (16 questions per skill and tier, 288 in all) are in the practice bank and the
   practice test."
4. `PROGRESS.md` and `docs/content-authoring.md` still describe eighteen texts and one list.
5. Copyright outside the US (section 2): seven of the new authors died in 1956 or later, so their texts are
   still protected where the term is life plus 70 years. A question for the owner if the app is sold outside
   the US.
6. Optional: order a reading skill's bank by family name (see the rough edge above).

### One side effect of the bank

The exam's skills share one random stream. The reading skills now draw 16 bank questions each, so the concept
banks of the skills that come after the first reading skill (`lit_poetics`, `lit_figures`, `lit_drama`) are
drawn differently from HEAD: the same families and terms, other draws (for example
`aplit-lit-lit-drama-easy-bank.json` differs in every question). Lessons are built before banks and are not
affected: the drama lesson files are unchanged, and the poetics, figures and narrative lesson files differ
only by the other agent's term-table edits. If the coordinator wants the concept banks left as they were,
the reading skills would have to be marked `isolated` in the course definition (`ap_exams.py`, not my file).
