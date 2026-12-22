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
