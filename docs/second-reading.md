# Blind second reading of the hand-written sets

Done on 22 December 2026 for v3.15.4. Every question below was answered from its
stimulus, prompt and options alone, in the order the app stores the options, before its
key, notes or explanation was opened. Doubts were written down before the comparison.

| Set | Questions | Agree with the key |
|---|---|---|
| SAT-suite short texts (`short_texts.py`, `short_texts2.py`) | 186 | 186 |
| ACT English essays (`act_essays.py`) | 100 | 100 |
| ACT Science passage sets (`act_science_sets.py`) | 36 | 36 |
| AP Literature texts 19 to 42 (`lit_texts2.py`, `lit_reading2.py`) | 288 | 288 |
| **All** | **610** | **610** |

## Found by reading, not by the comparison

No key was wrong. Six items had a flaw that the reader noticed while answering:

| Item | Flaw | Now |
|---|---|---|
| ACT essay "What the Green Was Hiding", 8 | "the vividest of all the reds" is standard English, so there were two right answers | "most vividly", an adverb before a noun |
| ACT essay "Rings of Glass", 2 | the passage has "oil lamps", but the key was the singular "lamp's light" | the key is "lamps' light" |
| ACT essay "Half a Lawn", 9 | Sentence 3 could also open its paragraph | Sentence 3 now has "after all", which needs a sentence before it |
| AP Literature, *Mrs. Dalloway* | the stem counted three sentences of Scrope Purvis's thoughts; the text has two | "two sentences" |
| Short text "The Account Book" | the key spoke of "lost pages"; the text says damaged and partly illegible | "unreadable pages" |
| Short text "Six Questions" | "whole people, the president among them" | "some leaders, the president among them" |

Each has a test in `tools/tests/test_second_reading.py`.

## Later sets

| Set | Release | Questions | Agree | Changed after the reading |
|---|---|---|---|---|
| Six ACT Science sets with graphs (`act_science_sets2.py`) | 3.16.0 | 36 | 36 | Three: the water for the fizzing tablets is now saturated with carbon dioxide first, since plain water would dissolve some of the gas; "with each further 10°C"; an option about the spacing of the boulder sites |

### v3.19.0 (22 December 2026)

Everything hand-written, and one draw or more of every computed form, was answered from a
sheet without keys by a session that had not written it.

| Set | Questions | Agree | What the reader changed |
|---|---|---|---|
| Short texts: words and structure | 110 | 110 | Five wordings that let a second option in |
| Short texts: main ideas, inferences, literature | 110 | 110 | Three wrong options no one would choose |
| Short texts: evidence and graphs | 95 | 95 | Three texts that did not match their table exactly, one rival cause |
| Short texts: notes and pairs | 90 | 90 | Seven wordings; a reason of its own for each of 180 wrong options |
| AP U.S. History source sets | 72 | 72 | 12 wrong options; a cut that had lost a sentence |
| AP World History source sets | 72 | 72 | 14 wrong options; one contestable key and one inexact key reworded |
| AP European History source sets | 72 | 72 | 11 wrong options, two of which gave another answer away |
| Several steps: ACT Math | 246 | 246 | Options ruled out by sign; impossible settings |
| Several steps: SAT | 192 | 192 | Impossible photo sizes and margins of error; right answers of one rank |
| Several steps: Chemistry, Biology, Physics 1, Environmental Science | 232 | 232 | Six stems that contradicted themselves or nature; notes for about 170 forms |
| Several steps: Calculus AB and BC, Precalculus | 222 | 222 | Options and notes in many forms; settings; signs |
| Several steps: Statistics | 74 | 74 | A form that ranked P-values by t, wrong in 9 of 3,000 draws; two defensible options |
| **All** | **1,587** | **1,587** | |

The options written during a reading have not themselves been read blind, except in the four
sciences. The 100 free-response tasks were each solved again by a second session before or
beside their scoring guides: two wrong values, five false or contradictory statements in model
answers and about a dozen rows that refused correct work were fixed
(`docs/fact-checks/frq-*.md`).

## v3.20.0

Read in the same way, each set by a session that had not written it, before its doubts were fixed.

| Set | Questions | Agree with the key | Doubts that led to a change |
|---|---|---|---|
| AP Literature, 18 texts | 216 | 216 | 26 questions reworded; the changed ones read again, 26 of 26 |
| AP Literature, one more text | 12 | 12 | none |
| AP Language, passages, drafts, audience | 240 | 240 | 87 questions touched, among them a poll of caption users quoted as a poll of all adults; read again, 87 of 87, nine more wordings |
| PSAT and PSAT 8/9 short texts | 115 | 115 | 41 questions reworded or moved; read again, 41 of 41 |
| AP U.S. History source sets | 90 | 90 | listed in `docs/fact-checks/v320-hist-us.md` |
| AP European History source sets | 90 | 90 | listed in `docs/fact-checks/v320-hist-eu.md` |
| AP World History source sets | 90 | 90 | listed in `docs/fact-checks/v320-hist-world.md` |
| The three histories, questions changed after that | 82 | 82 | none |

### v3.21.0 (29 December 2026)

Everything new or rewritten, by sessions that had not written it. Each log line in `content/reviews/log/blind-*.jsonl` says what was read.

| Set | Questions | Agree |
|---|---|---|
| AP Government, Computer Science Principles | 681 | 681 |
| AP Environmental Science, Biology | 508 | 508 |
| AP Macroeconomics, Microeconomics | 518 | 518 |
| AP Psychology, Statistics | 787 | 786 |
| AP World and European History sets | 312 | 312 |
| AP Physics 1, ACT English and Reading, PSAT 8/9 | 700 | 699 |
| AP Chemistry, Human Geography | 529 | 529 |
| AP U.S. History sets, ACT Science | 693 | 691 |
| AP Calculus, Precalculus | 1,631 | 1,631 |
| AP English Literature | 630 | 630 |
| AP English Language, SAT and PSAT texts | 441 | 441 |
| SAT and ACT grammar and evidence types | 1,336 | 1,333 |
| ACT Math, SAT-suite math | 2,640 | 2,639 |

The readers' doubts mattered more than their answers: second options that could be defended, false statements in notes, and options that
nobody would choose were found in several hundred pieces whose key was right.

Samples of generated questions were also worked without the key: 42 of 42 grammar items and 30 of
30 typed math items agree.

## Limits

- One reader, once. The reader was a new Claude session that had not seen the keys, and
  an earlier Claude session wrote the questions. The two may share blind spots, so this
  is weaker evidence than a reading by a teacher.
- Complete agreement also suggests that wrong answers are easy to rule out for a strong
  reader. This check says nothing about difficulty.
- The options were not reshuffled.
- The first 216 AP Literature questions were answered blind earlier (v3.7.0) and were
  not read again. Generated question families were not part of this reading.

To repeat it, use `tools/dev/blind_sheet.py`.
