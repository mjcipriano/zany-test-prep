# AP English Language, exam-length passages and drafts (v3.20)

Checked 27 December 2026, and again the same evening, when the pages of the College Board, Project Gutenberg, Wikipedia and
PubMed could be opened. "Read" means that the page itself was read. "Search" means that only a search tool's summary of the
page was seen, because the site is still refused; where two sources disagreed, the draft was cut down to what they share.

The figures marked "search" were gone over again on 28 December 2026: see `v321-aplang.md`.

## The format of the section

| Fact | Source | How read |
|---|---|---|
| 45 questions, 60 minutes, five sets; 23 to 25 reading and 20 to 22 writing questions; three essays in 2 hours 15 minutes; 12 May 2027 | https://apcentral.collegeboard.org/courses/ap-english-language-and-composition/exam | read 27 December |
| Sets 1 and 2: 11 to 14 reading questions; sets 3 and 4: 7 to 9 writing questions; set 5: 4 to 6 | Course and Exam Description (effective Fall 2024), page 109, https://apcentral.collegeboard.org/media/pdf/ap-english-language-and-composition-course-and-exam-description.pdf | read 27 December |
| Skill weights: reading 11-14, 13-16, 13-16 and 11-14%; writing 11-14% each | the same, page 108 | read 27 December |

The practice test deals 12, 12, 8, 8 and 5. The lengths of the exam's passages are not
published; "600 to 850 words" describes our passages, and the app does not claim more.

## The ten public-domain texts

All were extracted by `tools/dev/extract_lang_texts.py` from the file named in
`lang_texts.CREDITS[...]["source"]`; nothing was typed. All were first published well before
1931, so they are in the public domain in the United States in 2026. Standard Ebooks
releases its editions under CC0; the GITenberg repositories mirror Project Gutenberg.

| Text | First published | Checked at |
|---|---|---|
| Samuel Johnson, *The Idler*, No. 31, paragraphs 5 to 13 | 18 November 1758, *The Universal Chronicle* | https://en.wikipedia.org/wiki/The_Idler_(1758%E2%80%931760) (date, subject and venue, read). The date also heads the essay in the source file |
| Lady Mary Wortley Montagu, letter to Sarah Chiswell, all but its first paragraph | written 1 April 1717 (Old Style, as headed); printed 1763 | https://en.wikipedia.org/wiki/Turkish_Embassy_Letters (1763, read); recipient: *Selected English Letters*, https://www.gutenberg.org/ebooks/12515, "To Miss Sarah Chiswell" (read) |
| Benjamin Franklin, letter to Oliver Neave on swimming; seven numbered facts left out, and the text says so | *Experiments and Observations on Electricity*, 1769 edition, without a date | Printed in *The Complete Works*, vol. 2 (London, 1806), https://www.gutenberg.org/ebooks/48137 (read). The year 1769 and the name Neave (the source file prints "Neale"): founders.archives.gov, search |
| Florence Nightingale, *Notes on Nursing*, "Variety", from its fourth paragraph | London: Harrison, 1859; New York: Appleton, 1860 | https://en.wikipedia.org/wiki/Notes_on_Nursing (Harrison, 1859, read); the New York edition: search |
| Thomas Henry Huxley, "On a Piece of Chalk" | lecture at Norwich, 26 August 1868; *Macmillan's Magazine* the same year | https://en.wikipedia.org/wiki/On_a_Piece_of_Chalk |
| Mark Twain, "The Awful German Language", opening | *A Tramp Abroad*, 1880, Appendix D | https://en.wikipedia.org/wiki/The_Awful_German_Language ; https://en.wikipedia.org/wiki/A_Tramp_Abroad |
| Zitkala-Ša, "An Indian Teacher Among Indians", part IV, "Retrospection", whole | *The Atlantic Monthly*, vol. 85, 1900; *American Indian Stories*, 1921 | https://en.wikipedia.org/wiki/Zitkala-Sa (title, volume and year, read) |
| W. E. B. Du Bois, *The Souls of Black Folk*, chapter V, four paragraphs | 1903 | https://en.wikipedia.org/wiki/The_Souls_of_Black_Folk (the year); chapter in the Standard Ebooks file |
| Helen Keller, *The World I Live In*, chapter IV, opening | New York: Century, October 1908 | https://en.wikipedia.org/wiki/Helen_Keller (1908, read); https://www.gutenberg.org/ebooks/27683 ("Copyright 1904, 1908", read); the month: search |
| Virginia Woolf, "The Patron and the Crocus", opening | *The Common Reader*, 1925 (the source file shows "Copyright, 1925, by Harcourt, Brace") | https://www.gutenberg.org/ebooks/64457 (read) |

The other pages in the table were read on 27 December and agree: Huxley, Twain, Du Bois.

**Word for word against the copies on gutenberg.org (27 December 2026, by script).** The same: Johnson (12050), Montagu (17520),
Nightingale (17366 and 12439, the American edition), Huxley (10060, 1315 and 16729), Twain (119 and 5788), Zitkala-Ša (10376), Keller (27683),
Woolf (64457), Franklin (40236). Differences: Du Bois (408) has "class-rooms", "to-day" and "Leipsic", which Standard Ebooks
modernizes. Franklin's letter in the edition of 1806 (48137) has "chusing", "surprize" and "afterwards". Montagu's letter was
printed in more than one form: two later selections (12515, 10590) have "as much venom" for "as much matter" and lack a few
clauses. Ours is the text of 17520.

Changes to the source, all listed in the script: small capitals at three openings; "(sic)"
notes, note marks, sidenotes and italics removed; "ly" to "lie" (Montagu), "hookwinked" to
"hoodwinked" (Zitkala-Ša), a capital on "Regen" (Twain); paragraph breaks added in three
long paragraphs (Montagu, Twain, Du Bois).

Background lines shown above a passage: Montagu's husband was ambassador to the Ottoman
Empire (the chnm.gmu.edu page); Zitkala-Ša (1876-1938), Yankton Sioux, taught at the
Carlisle school (Wikipedia, New-York Historical; the sources disagree on the years, so none is given);
the boarding schools took Native children from their homes
and sought to erase their languages and cultures (Interior Department report, as summarized at
https://www.npr.org/2024/07/31/nx-s1-5051978/the-interior-department-concludes-3-year-probe-of-indian-boarding-schools);
"carbonic acid" was the older name of carbon dioxide (https://www.etymonline.com/word/carbon%20dioxide);
Du Bois was at Atlanta University from 1897 to 1910
(https://www.georgiaencyclopedia.org/articles/history-archaeology/w-e-b-du-bois-in-georgia/);
*The Idler* ran in the *Universal Chronicle* from 1758 to 1760; Keller (1880-1968) lost sight and
hearing at 19 months (https://en.wikipedia.org/wiki/Helen_Keller, read); the German line
is in *Faust*, Part One, read in the Project Gutenberg text (2229), and Charles T. Brooks's translation
(14460) gives it as "Renounce! renounce!", which our note words as "one must do without".

**Used on a real exam?** Searches for each of Montagu, Nightingale, Huxley, Twain, Zitkala-Ša,
Johnson and Keller together with "AP English Language" found no released exam that uses
these passages. That is weak evidence: most multiple-choice passages have never been
published, and no list of them was found. Franklin, Du Bois and Woolf were covered only by a
general search for lists of past passages. AP Lit in this app uses Du Bois's "Of the Coming of
John"; a test checks that no two sets, AP Lit's included, share a run of twelve words.

## Facts in the two essays and the nine drafts written for the app

By search unless a line says "read".

| Where | Fact | Source |
|---|---|---|
| Ninety-One Mallards | first count on Christmas Day 1900; Frank Chapman; the "side hunt"; 25 places; circles 15 miles across; one day between 14 December and 5 January | https://en.wikipedia.org/wiki/Christmas_Bird_Count (all of it, read); audubon.org, search |
| same | counts are corrected by hours of effort; some reported hours are improbable; watchers at feeders see more of some species | papers by Bock and Root 1981, Peterson 1995 and Dunn 1995 at https://sora.unm.edu |
| same | *Science*, 2019: net loss of 2.9 billion birds, 29%, since 1970; several surveys; radar shows a decline over ten years | abstract read through PubMed: Rosenberg and others, https://doi.org/10.1126/science.aaw1313 ("approaching 3 billion birds, or 29%"; radar over ten years) |
| Statement to the Hospital Board | 45 CFR 92.201: no reliance on a minor child to interpret except in an emergency until a qualified interpreter is available; in the rules since 2016 | https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-92/subpart-C/section-92.201 ; https://www.federalregister.gov/documents/2016/05/18/2016-11458/nondiscrimination-in-health-programs-and-activities |
| Goodbye to the Penny | last circulating strike 12 November 2025, Philadelphia; 232 years; 3.69 cents each in 2024; $85 million; still legal tender | https://en.wikipedia.org/wiki/Penny_(United_States_coin) (all of it, read; first struck in 1793, so 232 years). The same page says that Congress passed the Common Cents Act in September 2026, which lets a business round cash totals; the draft does not depend on it |
| same | rounding in Canada brings a grocery store about $157 a year | Cheung, *Atlantic Economic Journal* 2018, https://doi.org/10.1007/s11293-018-9584-8 , figure from CTV's report of it. The study found that stores gain; the industry disputes even that |
| Leave the Umpire In | ABS challenges from 2026; two a team, kept if right; pitcher, catcher or batter only; twelve cameras; graphic on the video board; 288 games, 4.1 challenges, 13.8 seconds; 72% of fans positive; 52.2% overturned; catchers did better than pitchers | https://en.wikipedia.org/wiki/Automated_Ball-Strike_System (2026, two challenges, kept if right, pitcher, catcher or batter; read). The spring figures, the cameras and the fan survey: search, https://www.mlb.com/news/abs-challenge-system-mlb-2026 ; https://www.mlb.com/news/automated-ball-strike-system-results-mlb-spring-training-2025 |
| With the Captions On | YouGov, 29 June to 5 July 2023, 1,000 adults: 63% under thirty, 38% of all prefer subtitles on; AP-NORC, 21 to 25 August 2025, 1,182 adults. **Corrected after the blind reading:** the reasons were asked of people who use subtitles, not of all adults: a third because of noise (40% of those under 45, 25% of older people), a quarter because of poor audio, about half to catch every word; trouble with accents 28% and 52%. News reports say "U.S. adults", and the first draft followed them | https://yougov.com/en-us/articles/45987-american-adults-under-30-watching-tv-subtitles ; https://apnorc.org/?p=11067 ("Closed captioning on? It's a generational thing") |
| Who Answers the Siren | nearly 900,000 volunteers in 1984; 635,100 in 2023; about two-thirds of firefighters | https://www.firehouse.com/careers-education/article/12213966/ ; National Volunteer Fire Council infographics of 2026 and 2020, https://www.nvfc.org |
| same | rooms with synthetic furniture burn much faster; property-tax relief for volunteers in Connecticut and New York | https://fsri.org/research/new-comparison-natural-and-synthetic-home-furnishings ; Conn. Gen. Stat. 12-81w; https://www.nysenate.gov |
| The Real Price of a Free Return | $890 billion, 16.9% of sales in 2024, as estimated by retailers; "bracketing" | https://nrf.com/media-center/press-releases/nrf-and-happy-returns-report-2024-retail-returns-total-890-billion ; https://www.nbcnews.com/news/us-news/retail-returns-890-billion-problem-rcna183359 |
| The Pen and the Keyboard | Mueller and Oppenheimer 2014 (67 students); Urry and others 2021 at Tufts (145; one report says 142); more words, more of them verbatim, no better or worse on the quiz; combined with similar studies, not significant | abstracts read through PubMed: https://doi.org/10.1177/0956797614524581 and https://doi.org/10.1177/0956797620965541 (74 typists and 68 writers, so 142; eight similar studies). The 67 students of the first study: psychologicalscience.org, search |
| Fifteen Dollars a Day | California pays $15 from the second day; employers need not pay; minimum wage $16.90 from January 2026 | https://courts.ca.gov/courts/jury-service/employer-information ; https://www.dir.ca.gov/DIRNews/2025/2025-118.html |
| same | "Be the Jury", 2022: $100 a day, low and moderate incomes, criminal trials; 84% could serve because of it | https://treasurer.sf.gov/economicjustice/reports/be-jury-one-year-evaluation-program |

The National Retail Federation figure is described in a question as the stores' own estimate: the report's
16.9% is what "retailers estimated".

Invented, and not presented as fact outside the drafts: every person, school and town
(Hollis High School, Easton Falls, Marsden, the county hospital), their figures,
and the counts on the bird counter's own road.
