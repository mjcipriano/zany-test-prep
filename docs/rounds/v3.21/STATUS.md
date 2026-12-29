# Round v3.21: where it stands, and how to go on

**Finished on 29 December 2026 and released as v3.21.0.** Kept as a record of how the round was run; what is left to do is in
`docs/handoff.md`. The branches named here can be deleted: everything in them is in `master`.

## What the owner asked for (28 December 2026)

> write the questions for the AP topics that have none, use as many subagents you need to get this done quickly - Do a full review with
> subagents of each test and have them fix anything - make sure you are logging somehow when questions have been reviewed by memory vs via
> search - so you don't need to search again and check it again - keep all this type of data in the repo - do this is a premium manner.
> when done just merge and release.

So: when every step below is done and every check passes, merge to `master` and let the Release workflow publish v3.21.0. No further
question is needed; show screenshots of the new questions on the way.

## Where everything is

| What | Where |
|---|---|
| The round's own branch, with everything merged so far | `integrate/v3.21` |
| Every helper's work, finished or not, with uncommitted files | `wip/v3.21-helpers` (one commit whose parents are all helpers' heads; `BACKUP.tsv` beside this file, in that branch, names them) |
| How to review and log | `docs/review-guide.md`, `tools/review_log.py --help` |
| The briefs given to the helpers | `helper-brief.md`, `blind-reader-brief.md` here (`$S` is the coordinator's scratch folder) |

To take up a helper's work in a new session:

    git fetch origin wip/v3.21-helpers integrate/v3.21
    git show origin/wip/v3.21-helpers:docs/rounds/v3.21/BACKUP.tsv      # helper, branch, last commit, snapshot
    git worktree add -b v321/<helper> ../wt/<helper> <snapshot>

then give a new helper the brief, the helper's row in the table below, and "continue from the present state of your branch;
`review_log.py todo` says what is left". The log makes that cheap: what is logged and unchanged need not be read again.

## Steps

1. Helpers finish their part (table below). Merge each branch into `integrate/v3.21` after reading a sample; build the exam, run
   `review_log.py index`, `status`, `validate_content.py`. The three SAT-suite tests share passages by density rank: build all three after
   merging any of `suitetexts`, `texts3`, `satmath`, `satrw`.
2. Fresh readers answer every piece whose log line says "(author)" without the key (`blind-reader-brief.md`). Done: AP Language,
   PSAT pairs (160 of 160). Running: AP Literature. To do: every other course as it is merged.
3. Rebuild all 23 exams, `dev/rebump_versions.py --all`, `review_log.py index`, then `review_log.py check` must be empty and
   `review_log.py report` writes `docs/reviews.md`.
4. Practice tests: courses with new sets have a `sets` rule in `ap_exams*.py`; `test/unit/ap_exams_test.dart` may state the old layouts.
5. Bump `pubspec.yaml` and `lib/core/app_info.dart` to 3.21.0+54; update PROGRESS.md, README.md, `docs/handoff.md`, `docs/roadmap.md`
   (topics without questions, five choices, AP Language now four tests), `docs/second-reading.md`, `docs/release-readiness.md`.
6. Whole Python suite, strict audit, `dart format`, `flutter analyze`, `flutter test`; push; CI and the Device smoke test green.
7. Screenshots to the owner; merge to `master`; watch the Release workflow; check the tag, the signature and the download.
8. Ask the owner to delete `integrate/v3.21`, `wip/v3.21-helpers` and `fix/table-questions` (a cloud session cannot).

## Decisions made on the way

- AP Human Geography, Macroeconomics and Microeconomics get FIVE answer choices: College Board's course files of 2026 print A to E, and its
  list of changes records a cut to four only for the two English courses (evidence: `docs/fact-checks/v321-aphug.md`, `v321-apmacro.md`).
  Each term has a fourth wrong definition and near miss of its own: a borrowed one would be the right answer to another question.
- 57 released questions had a wrong option that says the same as the right one (13 plainly, 44 by an unstated order). Fixed on
  `v321/satmath2` and `v321/actmath`; `tools/audit/twins.py` keeps it from coming back.
- Generated content is not committed on helper branches; tests that compare it with the source fail on `integrate/v3.21` until step 3.
- Two hard PSAT pairs and about ten SAT pairs are longer than the real test's 150 words (`test_passages.py` asks for 90 to 140 words a
  text there). Open.

## Helpers

| Helper | Part | State |
|---|---|---|
| `v321/calc` | AP Calculus AB, BC | finished, read blind, merged |
| `v321/precalc` | AP Precalculus | finished, read blind, merged |
| `v321/stats` | AP Statistics | finished and merged; waits for a blind reader |
| `v321/physics` | AP Physics 1 | finished and merged; waits for a blind reader |
| `v321/chem` | AP Chemistry | finished and merged; waits for a blind reader |
| `v321/bio` | AP Biology | finished and merged; 77 pieces wait for a blind reader |
| `v321/apes` | AP Environmental Science | finished and merged; its new questions wait for a blind reader |
| `v321/csp` | AP Computer Science Principles | finished and merged; 159 pieces wait for a blind reader |
| `v321/macro` | AP Macroeconomics | finished and merged; its new questions wait for a blind reader |
| `v321/micro` | AP Microeconomics | finished and merged; 91 pieces wait for a blind reader |
| `v321/gov` | AP Government | finished and merged; 246 pieces wait for a blind reader |
| `v321/psych` | AP Psychology | finished and merged; 309 sets wait for a blind reader |
| `v321/hug` | AP Human Geography | finished and merged; waits for a blind reader |
| `v321/ush` | AP U.S. History | finished and merged |
| `v321/world` | AP World History | finished, facts looked up, read blind, merged |
| `v321/euro` | AP European History | finished, facts looked up, read blind, merged |
| `v321/lang` | AP English Language | finished and merged |
| `v321/lit` | AP English Literature | finished and merged |
| `v321/satmath` | SAT suite math 1: math_gen, math_extra, lessons, coverage | finished and merged |
| `v321/satmath2` | SAT suite math 2: typed_gen, hard_sat, gaps_gen, psat_math | finished and merged; with blind-k |
| `v321/satrw` | SAT and ACT grammar and evidence types, lessons, coverage | finished and merged; with blind-j |
| `v321/suitetexts` | SAT passages and short texts (texts1) | finished and merged; rewritten pairs and options with blind-eng |
| `v321/texts2` | PSAT passages and short texts | finished and merged |
| `v321/texts3` | PSAT 8/9 passages and short texts | finished and merged; rewritten options wait for a second reader |
| `v321/actmath` | ACT Math | finished and merged; with blind-k |
| `v321/actsci` | ACT Science | finished and merged; waits for a blind reader |
| `v321/acteng` | ACT English and Reading | finished and merged; waits for a blind reader |
| `v321/blind-eng` | blind reader: Language, PSAT and SAT pairs | finished and merged, 441 of 441 |
| `v321/blind-lit` | blind reader: Literature | finished and merged, 630 of 630 |
| `v321/blind-a` | blind reader: CSP, Government | finished and merged, 681 of 681 |
| `v321/blind-b` | blind reader: Environmental Science, Biology | finished and merged, 508 of 508 |
| `v321/blind-c` | blind reader: Macro, Micro | finished and merged |
| `v321/blind-d` | blind reader: Psychology, Statistics | finished and merged |
| `v321/blind-e` | blind reader: World and European History sets | finished and merged |
| `v321/blind-f` | blind reader: Physics 1, ACT English and Reading, PSAT 8/9 options | finished and merged |
| `v321/blind-g` | blind reader: Chemistry, Human Geography | finished and merged |
| `v321/blind-h` | blind reader: U.S. History sets, ACT Science | finished and merged, 691 of 693 |
| `v321/blind-i` | blind reader: Calculus, Precalculus | finished and merged, 1,631 of 1,631 |
| `v321/blind-j` | blind reader: SAT and ACT grammar types | finished and merged, 1,333 of 1,336 |
| `v321/blind-k` | blind reader: ACT Math, SAT suite math | finished and merged, 2,639 of 2,640 |
| `v321/lookups` | the last 48 pieces resting on memory | finished and merged |
