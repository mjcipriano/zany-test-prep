# Reviewing content, and logging what was checked

The app's questions are made from about 4,700 pieces: rows of facts, texts with their questions,
computed question types, lessons and free-response tasks. A review is done piece by piece and logged
in `content/reviews/log/`, so nobody has to check, or look up, the same thing twice. The log is tied to
the exact text: change a piece and its review lapses by itself.

| Where | What |
|---|---|
| `content/reviews/units/<exam>.json` | every piece that ships, with a fingerprint; written by `review_log.py index` |
| `content/reviews/log/*.jsonl` | the reviews: how the answer was checked, how the facts were, the pages read, by whom, when |
| `content/coverage/*.json` | every topic of an official course description and the pieces that test it |
| `docs/reviews.md` | the summary, written by `review_log.py report` |
| `docs/fact-checks/` | longer notes: what a page said, what was not confirmed |

CI fails when something ships without a current review, or an official topic has fewer than four questions.

## The commands

    python3 tools/review_log.py todo   --exam apbio [--kind fact]        what still needs a review
    python3 tools/review_log.py todo   --exam apbio --basis memory       what was never looked up
    python3 tools/review_log.py sheet  --exam apbio "fact:bio_cells/*"   the full text of pieces
    python3 tools/review_log.py sheet  --exam apbio "family:*" --draws 4 four questions of each tier
    python3 tools/review_log.py blind  --exam apbio "set:*" --keys /tmp/k.jsonl   questions without answers
    python3 tools/review_log.py record apbio reviews.jsonl               log reviews (one JSON object a line)
    python3 tools/review_log.py carry  apbio "family:x" --why "…"        keep a review after a harmless change
    python3 tools/review_log.py coverage --exam apbio --all              questions for each official topic

After a change: `generate_content.py --exam X`, `dev/rebump_versions.py` (it also writes the bundles),
`review_log.py index --exam X`, then `record`.

## How to say what a review rests on

A review names two things. Be exact; the point of the log is that the next person can trust it.

| `answer`: how the right answer was checked | `facts`: how statements about the real world were checked |
|---|---|
| `computed`: worked out again, by code that does not use the generator's answer, or by hand step by step | `source`: a page was opened and says so |
| `passage`: it follows from the text, table or picture shown | `search`: only the summary of a web search says so |
| `source` / `search`: as in the next column | `memory`: the reviewer knows it; nothing was looked up |
| `memory`: the reviewer knows it; nothing was looked up | `none`: the piece states nothing about the real world |

- If one statement that matters rests on memory, the piece rests on memory. Never write `source` for a
  page you did not open.
- `sources` holds `"URL — what the page says"`. When an earlier note in `docs/fact-checks/` already
  confirms the statement, do not search again: give the path of the note, `"docs/fact-checks/fact-us.md — row
  'Bacon's Rebellion' confirmed"`, and use the basis that the note itself had.
- One page can cover many rows; name it for each.
- `verdict`: `ok`; `fixed` (changed, and this review is of the new text; say in `note` what was wrong);
  `open` (still a doubt; say which in `note`).

## What to look for

**Every piece.** One answer is right and no other can be defended. The explanation gives the real reason
and matches the numbers and names in the question. The note on each wrong option says why that option is
wrong. Nothing but knowledge points to the answer (`docs/question-rules.md`, section 3). The wording is
what a good teacher would write, in plain American English. It fits a phone and a 16-year-old.

- **`fact:`** The definition agrees with a source and with the course description. Each situation shows
  this term and no other term of its table. The wrong definitions are wrong but tempting. A near-miss
  misses for a clear reason. Cause, effect and date of a historical development each agree with a source.
- **`form:`** Read the template once with three or four rows put through it.
- **`family:`** Read at least four draws of each tier. Solve them yourself before looking. Better: write a few
  lines that solve any draw from its prompt, and run a few hundred. Are the numbers possible, is hard
  harder than easy, would the wrong answers come from real mistakes?
- **`set:`** Answer the questions blind first (`blind`). Then compare, and check the text's facts and credit line.
- **`card:`** Is every sentence true? Does the lesson teach what the questions of that tier ask?
- **`task:`** Solve it. Would the rubric accept every correct solution? Does the model answer earn every point?

## Topics

`content/coverage/<exam>.json` lists the topics of the official description with its address and the date
it was read, and for each the pieces that test it (shell patterns of unit ids):

    {"exam": "apbio", "source": {"title": "AP Biology Course and Exam Description, effective Fall 2025",
                                  "url": "https://apcentral.collegeboard.org/…", "read": "2026-12-28"},
     "topics": [{"code": "7.9", "title": "Phylogeny", "units": ["family:ap_data_bio.bd_clado*", "set:apbio-outgroup-*"]},
                {"code": "4.1", "title": "…", "not_tested": "free response only", "units": []}]}

Where the official list is one of skills and a set of questions tests several of them, `"questions": {"set:lang-birds": "1.A 7.A 3.A …"}`
gives the code of each question of the set in the order of its source, and only those with the code are counted (see `aplang.json`).
Where a question can count for more than one topic, name it in the topic instead, in the order `sheet` prints them:
`"set:essay-bakery#3,10"` is the third and the tenth question (see `act-english-reading.json`).

List a piece only where its questions really are about the topic. New questions for a topic go in
`tools/content_gen/topics_<name>.py`; that package's `topics.py` explains the format.
