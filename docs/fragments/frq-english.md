# Free response: AP English Language, AP English Literature, AP CSP (`frq_english.py`)

22 December 2026. "W:" is the English Wikipedia article of that title. Web pages were read through a summarizing
reader, so page contents below are its report; the public-domain texts were cut by script from the files themselves.

## Contents

| Exam | Tasks |
|---|---|
| `aplang` | Synthesis (streetlights, six sources); Rhetorical Analysis (Lincoln to Conkling); Argument (William James); extra Rhetorical Analysis (Stanton) |
| `aplit` | Poetry Analysis (Frost); Prose Fiction Analysis (Mansfield); Literary Argument (a character who waits); extra Prose Fiction Analysis (Chesnutt) |
| `apcsp` | Written Response 1 and 2 on one sample program; extra Written Response 2 on a second program |

## Exam formats read

- AP Lang: AP Central exam page (12 May 2027) and the course description (Fall 2024), free-response overview. Three questions, 2 h 15 min with
  a 15-minute reading period, 55%. Order: Synthesis (six sources, two of them visual, at least one quantitative; use at least three),
  Rhetorical Analysis (passage of about 600 to 800 words), Argument. About 40 minutes each. Six points each: thesis 1, evidence and commentary 4,
  sophistication 1. The 2025 (set 1) and 2026 scoring guidelines were read for the structure and to stay off their topics.
- AP Lit: AP Central exam page (5 May 2027) and the course description (Fall 2024, V.1). Three questions, 2 hours, 55%. Order: Poetry Analysis (100 to
  400 words), Prose Fiction Analysis (600 to 800 words), Literary Argument (a list of about 40 titles, or the student's choice). 40 minutes each, the same
  six points. A list of past open prompts (mseffie.com, 1959 to 2026) has none on waiting; the nearest is 2024, on putting off a decision.
- AP CSP: AP Central exam page (14 May 2027), the course description (Fall 2023) and the scoring guidelines for 2024 set 1, 2025 sets 1 and 2, and 2026.
  Two questions, four prompts (1, 2(a), 2(b), 2(c)), 60 minutes together, on the student's own program with the Personalized Project Reference in view; one point
  for each prompt. The wording changes every year inside four fixed categories, so our prompts keep the categories and ask new things.
  The reference holds four code segments: a procedure with a parameter, selection and iteration; a call to it; a list being filled; the list being used.

Choices of ours, not official: 55 minutes for the synthesis task (15 reading and 40 writing); the split of the CSP hour into 15 and 45; the
four evidence points written as four cumulative rows (the exam describes levels from 0 to 4).

## Texts (all Project Gutenberg files, GITenberg mirrors)

Each excerpt was checked as a run of words in its file. Changes: line wrapping, curly quotation marks, dashes, italic markers, and the two noted.

| Text | File | First published |
|---|---|---|
| Lincoln, letter to J. C. Conkling, 26 Aug 1863 | 3253, Papers and Writings, Complete. A missing full stop supplied after "bore an honorable part in it" | 1863 |
| Stanton, "The Solitude of Self" | 29870, History of Woman Suffrage IV, which prints it "in part"; its rows of dots are kept and explained | 1892; this volume 1902 |
| Stevenson, "A Plea for Gas Lamps" (two excerpts) | 386, Virginibus Puerisque | 1881 collection (robert-louis-stevenson.org) |
| Frost, "The Wood-pile" | 3026, North of Boston. First word "OUT" set as "Out" | 1914 (W: North of Boston) |
| Mansfield, "The Voyage" | 1429, The Garden Party | 1921 (W: The Voyage (short story)) |
| Chesnutt, "The Wife of His Youth" | 11057 | 1898 (W: The Wife of His Youth) |
| Wharton, The Age of Innocence (quoted in an essay only) | 541 | 1920 (note in the file) |
| James, Principles of Psychology II (the quotation in the Argument prompt) | 57634 | 1890 (W) |

The two prose passages run to 867 and 803 words, slightly over the official range, so as to end where the scene ends. The Lincoln letter and the
Chesnutt story use the racial terms of their time; a source note says so for the letter.

## Claims checked

| Claim | Page | Result |
|---|---|---|
| Conkling read the letter at a Union rally in Springfield on 3 Sept 1863 | abrahamlincolnonline.org | confirmed |
| Vicksburg and Port Hudson fell in July 1863 | W: Siege of Port Hudson | confirmed (4 and 9 July) |
| Stanton spoke to congressional committees in 1892; active since 1848 | W: Elizabeth Cady Stanton; the volume itself | confirmed. Sources differ on the day, so no day is given |
| Women could not vote nationally in most states in 1892 | W: Women's suffrage in the United States | confirmed |
| 62 local authorities in England and Wales; no evidence of more collisions, little evidence of harm from crime | PubMed 26219885 | confirmed |
| New York, 2016: lighting towers in about 40 of 80 high-crime developments, at random; serious outdoor night crime down at least 36% | NBER Digest, July 2019 | confirmed |
| Tribute in Light: seven nights 2008 to 2016, about 1.1 million birds, radar, slowing, circling, calling, recovery within minutes | PMC5651764 | confirmed |
| Shielded lamps send light down; globes do not | National Park Service, outdoor lighting principles | confirmed |
| Soccer advantage, and going back "within a few seconds" | theifab.com, Law 5 | confirmed |
| First O-ring erosion in flight on the second shuttle flight, Nov 1981; Challenger, Jan 1986, right booster, seven dead | Rogers report I ch. 6; W: Space Shuttle Challenger disaster | confirmed |
| Feynman's two sentences | Rogers report II appendix F, fetched twice, same words | confirmed |
| Authors of the 35 works listed | thegreatestbooks.org (Modern Library list), mookseandgripes.com (BBC list), W: Pulitzer Prize for Drama, W: Le Monde's 100 Books, and the W: page of each other work | confirmed |
| An index past the end of a list stops the program | CSP exam reference sheet | confirmed |

Invented and labeled so in the source notes: Alder Falls, its people, its foot count and costs, the firefly count. The student voice in the Argument essay is
invented too.

## Checks

`tools/tests/test_frq_english.py` finds every quotation of every essay in its text, recomputes the town's figures, and runs both sample programs (and the
faulty versions the answers describe) through a small interpreter.

## Not done or not verified

- The text-based sources written for the synthesis set run to about 260 to 290 words with their notes (Stevenson 305); the official ones are about 500.
- The street-lamp leaflet was looked at in a rough drawing made from its data, not in the app. Neither figure has been seen in the app.
- That "a character who waits" was never an official prompt rests on one teacher's list.
- Each model essay was scored against its guide by its writer only.
