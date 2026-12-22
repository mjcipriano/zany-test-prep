# hard-act: multi-step questions for ACT Math

`tools/content_gen/hard_act.py`, tests in `tools/tests/test_hard_act.py`. 123 structures over
all 30 math skills (3 to 6 a skill), one question from each: 123 questions. `EACH = 2` or `3`
doubles or triples that; every structure was drawn 300 times without failing.

## What the late questions ask

- Read: act.org "What's on the ACT Test" (sections page) and "Preparing for the ACT Test"
  2025-2026 (first 100,000 of 179,000 characters, through a summarizing reader that listed only the
  topics of questions 31 to 45, not their text), and `docs/gaps/act.md`.
- The guide says basic formulas are assumed and complex ones need not be recalled. So the laws
  of sines and cosines, the area of a triangle from two sides and an angle, and the volumes of
  a cone and a sphere are given in a note.
- No question was copied or adapted.

## The ACT build and hard_tasks

`Builder.build_data_bank` calls the family directly. It skips three things that `_draw` does
for the other ACT questions. None matters for Math:

- `act_no_change` (the plan's only transform) returns every question outside English unchanged;
- `_act_accept` refuses only student-produced answers, and `ask` always gives four options;
- `_act_exclude` drops only families marked `sat_only`.

The option count is set (`option_count_for` gives 4 for ACT Math). An English family registered
through `hard_tasks` would miss the NO CHANGE format.

## Checked claims

| Claim | Page read | Result |
|---|---|---|
| A level in decibels is 10 times the base-10 logarithm of a ratio of intensities; ratios of 10, 100 and 1,000 are 10, 20 and 30 dB | Wikipedia, "Decibel" | confirmed; the formula is given in the question, and no sound is named |
| 1 liter is a cube with edges of 10 cm | Wikipedia, "Litre" | confirmed; given in the question |
| 3 ft = 1 yd, 12 in = 1 ft, 16 oz = 1 lb, 4 qt = 1 gal | Wikipedia, "United States customary units" | confirmed; all given except 12 in = 1 ft in the rolling-wheel question |
| F = (9/5)C + 32 | Wikipedia, "Fahrenheit" | confirmed; given in the question |

Every setting (shops, trails, cultures, surveys) is invented, with no named place, person or study.

## Rules learned

- An unsimplified answer beside whole-number options is a tell. Where the answer is a root,
  most wrong answers are roots too.
- tan a · tan b = 1 when a + b = 90°, and tan 45° = 1: either makes two of the
  "which expression" options equal. The test evaluates expressions, which is how this was found.
- cos 40° = −cos 140°, so "the wrong angle with the wrong sign" is a second right answer in a law
  of cosines question. It is not offered.
