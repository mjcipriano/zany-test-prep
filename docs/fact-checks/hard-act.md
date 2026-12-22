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

## Blind reading (22 December 2026)

One reader answered all 246 questions of `EACH = 2` (two from each of the 123 structures) from the
sheet alone, before opening the module or its test. All 246 keys agreed. The explanations and notes
were then read for one question of each structure. After the fixes, two or three new draws were read of
most changed structures and of those that ask in more than one form (for some, the question and
options only).

Nothing was undefined and no question had two right answers. Faults found, all mended in the structures:

- A shortcut: with u = ⟨4, −5⟩ and v = ⟨4, 2⟩ the first component gives a + b at once. Equal
  components are drawn again.
- "Farthest above the line" with only one point above it. At least two lie on the side asked about,
  and the table's columns are named instead of "the first quantity".
- Options that are negative numbers for an area or a volume (216 − 216π, 54π − 216, 25/2π − 50) rule
  themselves out. They are gone; a test checks six skills for options that are not positive.
- cos θ of an acute angle with two negative options left two to choose from. Now three options have
  the right sign (the new one takes sin θ + cos θ = 1).
- The right midline was the only one of its kind in some cosine-curve questions.
- Settings: two points "on opposite sides of a cliff", a canoe with an "engine setting", a flagpole of
  any height, a tractor worth $400, a small Ferris wheel that takes 20 minutes, an observer on a buoy, a
  baker's $4 for four hours of work, a commute of several hours, "a committee" of baseball pitchers.
  Heights, amounts and periods now fit the thing named.
- "At least one" with two trials was too easy for this tier: three or four.
- Notes: a half-life note that did not give the slip behind its number, one note shared by three
  wrong powers of i, "Over a hour", "1 · (6)".

Rule learned: check that no option is ruled out by its sign alone, and that a figure or table gives
more than one candidate for a "farthest" or "greatest" question.

Not judged: how the questions look on a phone, and difficulty as measured on students. Shorter items
in the set (the median interval, one f⁻¹(g(a)) from a table, the fourth vertex) are hard in idea and quick to do.
