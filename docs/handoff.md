# Handoff: where the project stands and what to do next

Written at v3.15.3 and rewritten at v3.20.0 (27 December 2026), for whoever picks the work
up next, person or agent. Read `CLAUDE.md` first for the working rules; this file is the
to-do list and the things learned the hard way. Keep it current: strike an item when it is
done and say where the evidence is.

## Where things stand

- 23 exams (SAT, PSAT, PSAT 8/9, ACT, 19 AP courses), 101,060 questions, all passing the
  validator and the answer-key audit, both of which CI runs on every push.
- Until v3.19.0 CI showed green while part of the Python tests failed or did not load
  (`tools/tests/test_ci.py` now guards against it), and a release did not wait for CI. Since
  v3.20.0 it does.
- `docs/release-readiness.md` is the checklist for calling a version ready. One line needs a
  person with a phone: `docs/phone-check.md`, about 15 minutes.
- `docs/fact-checks.md` is the ledger of what was checked against a source;
  `docs/roadmap.md` lists the known limits; `docs/gap-report.md` compares each exam with its
  official specification.

## What is left, in the order I would do it

1. **The owner uses it on a phone** (`docs/phone-check.md`). Only the owner can.
2. **From 1 January 2027** the works of 1931 are in the public domain in the United States, not
   before. `docs/aplit-1931.md` ranks what AP Literature could take and what to check.
3. **What the review log still marks** `search`: open the page if it can be opened (`review_log.py todo --exam X --basis search`), and
   the single SAT-suite passages longer than the official 150 words.
4. **Hard-tier lessons for the ACT and for reading and writing.** SAT and PSAT math have them since v3.21.0
   (`teaching_suite.py`), ACT Math in 7 of 30 skills (`hard_lessons_act.py`); the rest has one lesson for all tiers.
5. **Several data questions on one study** (Biology, Chemistry, Psychology, Government) and
   pictures for Government and Human Geography (`history_sets.image`, `tools/dev/add_image.py`).
6. **Calculator-active items** for the calculus courses and Precalculus.
7. **A practice test that can be left and resumed.** It needs a stored record of the questions,
   answers and time left, and a decision whether the clock runs while the student is away.
8. **A teacher's reading.** Every blind reading so far was by another Claude session.

Not confirmed, for lack of a page that opens: the AP Environmental Science reference sheet (only
in Bluebook), most figures in the AP Language student drafts, and the lines marked "search" in
`docs/fact-checks/v320-*.md`.

## Housekeeping

- The old branches are gone (28 December 2026); only `master` and `ci-screenshots` (made by the
  Screenshots workflow) stay. A cloud session cannot delete a remote branch (the proxy refuses),
  so give the owner the command. The October hat art is in the avatar repository under the tag
  `v3.2.0`; the app's code for it is in `master`.
- **A shallow clone miscounts.** Ask GitHub before believing a count of unmerged commits:
  `gh api repos/<owner>/<repo>/compare/master...<branch> --jq .ahead_by`.
- Sites a cloud session needs for sources are allowed one by one in its environment settings
  (College Board, ACT, Library of Congress, National Archives, Gutenberg, Avalon, Wikimedia with
  `thumb.wikimedia.org`). `docs/fact-checks/v320-images.md` and the ledgers in `content/images/`
  show which were used.

## Things learned the hard way

**Before a release (v3.21.0)**

- Run what CI runs, and look at the exit code, not at the last lines: `python tools/audit/automated_checks.py --strict; echo $?`. Read
  through `tail`, its result looked clean while two questions failed.
- Math draws and reading draws of the SAT suite share one random sequence, so a change in one can push a type of the other over a limit in
  `test_length_tells`. Run it on the built bundles after the last merge.

**Several writers at once (v3.19.0, v3.20.0)**

- Give every writer the project's own Python (3.12). On a newer one, number formats such as
  `f"{Fraction(1200):,}"` work locally and stop the build in CI; it happened twice in one day.
- Read a sample of each branch before merging it, and run the checks again after each merge, not
  only on the branch: a merge without a text conflict once left an import that did not compile.
- Two helpers find the same fault and fix it twice. Say who owns which module when it comes up.
- A usage limit can stop every helper at once. Ask for a commit after each part.
- Measure on the device before believing a speed-up: parsing in the background removed the freeze
  and doubled the wait. Loading less (the small bundle first, the bank after) solved both.

- Shared code first, then one module and one test file for each writer, each in its own
  `git worktree` and branch, with a written brief. Shared files (`exam.yaml`,
  `skills.yaml`, the ledger) belong to whoever merges. There was one text conflict in 40
  branches.
- Generated content is not committed on a writer's branch; it is regenerated once after merging.
- The most useful step was a second session that had not written the work, given a sheet
  without keys. Agreement was total, and it still found faults in almost every set.
- Look at the shipped content drawn on a phone, not at fixtures:
  `test/screenshots/real_content_preview_test.dart`. It found tables that no test covered.
- Subscripts, arrows and Δ show as boxes in those pictures because the test fonts lack them;
  a phone falls back to its system font.

**Content changes**

- Run `python3 tools/dev/rebump_versions.py` after every content change and before
  committing. It resets each changed exam's version to `master`'s and bumps it once, so
  a branch with five content commits still bumps each exam one step.
- A course draws all its questions from one random stream. Adding or removing a draw
  redraws every later question in that course. Rewording a row does not. Add new
  hand-written sets after the existing ones so ids and option order hold.
- Passage text is stored as Python string literals split across lines.
  `tools/dev/edit_literals.py` replaces a phrase across those breaks and fails loudly
  if the phrase is found more or fewer times than expected. When a passage changes,
  search its questions for the words that changed: options and explanations quote the
  passage.
- `tools/dev/passage_claims.py PASSAGES 0 84` prints the sentences of each reading
  passage that carry a name, date or figure.

**Checks before a push**

- `python3 tools/dev/run_tests.py` (every Python test, in parallel, about four minutes).
  From v3.6.0 to v3.19.0 CI showed green while five test modules failed to load: the step
  ended in `| tail -40`, and GitHub's default shell returns the status of `tail`. Read the
  last line of the log, not only the tick.
- `python3 tools/validate_content.py` (must report all 23 exams passing)
- `python3 tools/audit/automated_checks.py --strict` (every exam; also a CI step)
- The Flutter SDK is not preinstalled in the cloud workspace but can be downloaded from
  `storage.googleapis.com` (see `CLAUDE.md`). Without it, write Dart to pass `dart format` the first time: anything that
  fits in 80 columns is joined onto one line; a collection literal that contains
  another always splits; one argument per line when a call does not fit.

**Releases**

- A push to `master` with a version that has no tag publishes a release. Bump
  `pubspec.yaml` and `lib/core/app_info.dart` together. Never push tags by hand.
- Ask the owner before every merge to `master`, with screenshots. The instruction of
  December 2026 to release each finished round without asking no longer holds.
- Since v3.20.0 the Release workflow runs all of CI first and publishes only if it passes.

**Looking at a screen**

- Add a test under `test/screenshots/` (tagged `screenshots`) that renders the real
  widget at 360 by 780. On a throwaway branch, give `screenshots.yml` a `push` trigger
  for that branch, push, then
  `git fetch origin +refs/heads/ci-screenshots:refs/remotes/origin/ci-screenshots` and
  read the PNGs from `build/previews`. Do not merge the throwaway branch.

**Looking facts up**

- Fetch the page and ask for specific items "from this page only", with a word limit
  and "not stated" where absent. Several fetches can run at once. For a table of terms,
  ask for the page's definition of each and compare by reading. For dates, give the
  event and year and ask for OK, DIFF or ABSENT.
- The page reader works from cached copies and sometimes misreads. Twice it reported a
  contradiction that a second, more exact question dissolved, and once two sources
  disagreed (Wikipedia and John Snow's own report on the Broad Street deaths). When a
  number matters, ask twice or find the primary source.
- Chapter summaries are thin. Glossary ("key terms") pages and the subject's own
  article confirm far more.
- If a claim cannot be confirmed, cut it down to what the source says, and reword the
  questions that quoted it. Do not leave a confident sentence standing on memory.
- Unnamed studies in passages and short texts are invented on purpose (see "Left as
  invented, by design" in the ledger). Do not attach a real researcher's name to one.
