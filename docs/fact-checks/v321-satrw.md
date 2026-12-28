# v3.21: grammar and evidence types, notes questions (log `satrw`)

Covers the computed types of `rw_gen.py`, `rw_extra.py`, `rw_act.py`, the pools
`rw_synthesis.py` and `rw_concision.py`, and the notes questions of the short texts.

## What the official pages say (read December 28, 2026)

- **Assessment Framework for the Digital SAT Suite, Table A34** (satsuite.collegeboard.org):
  the reading and writing testing points are the same for SAT, PSAT/NMSQT and PSAT 8/9; only the
  text complexity differs (no grades 12-14 texts in PSAT 8/9). Conventions points: linking and
  boundaries of clauses, supplements, end marks, agreement, verb forms, tense and aspect,
  modifier placement, genitives and plurals.
- **Answer explanations of official SAT practice tests 4 to 11** (satsuite.collegeboard.org): no
  explanation tests hyphens or quotation marks; none calls a conjunction beside an adverb
  ("and moreover") or a semicolon before a conjunction an error. Tested and formerly missing here:
  the end mark of direct and indirect questions, a title before a name without commas, and pairs
  of plural and possessive nouns. `punct_hyphen` and `punct_quotation` were removed for that reason;
  `bnd_end_mark`, `punct_title_name` and `punct_two_nouns` were added.
- **ACT English standards** (www.act.org): reflexives, who and whom, parallelism, shifts of
  person, comparatives and superlatives, confused words. Hyphens and quotation marks are on no list.

## Not checked yet

- Real-world statements inside the transition and boundary sentences are from memory where the log
  says `memory` (for example: monarchs, vanilla, wind power, spider silk, coral reefs, sea otters).

## State of the work and what is left

Done: all types rebuilt so that the options do not give the answer away (`test_rw_tells.py`);
33 notes questions rewritten; a reason of its own for 126 wrong options that shared one sentence.

Left, in order:

1. `card:*` lessons of the reading and writing skills: read them against the changed types
   (disputed usage was removed; titles, end marks and noun pairs are new) and log them.
2. Look up the statements that the log marks `memory`.
3. `content/coverage/sat-rw.json`, `psat-rw.json`, `psat89-rw.json` from Table A34, if missing.
