# Handoff: where the project stands and what to do next

Written at v3.15.3, updated at v3.19.0 (22 December 2026) and checked at handover on
24 December 2026, for whoever picks the work up next, person or
agent. Read `CLAUDE.md` first for the working rules; this file is the to-do list and
the things learned the hard way. Keep it current: strike an item when it is done and
say where the evidence is.

## Checked at handover (24 December 2026)

The owner asked for everything to be merged and released and for notes to be left for
the next agent. Checked that day, against GitHub and not from memory:

- **Nothing is waiting to be merged.** `master` is at the merge of `content/big-projects`
  (`390cb120`), which is release v3.19.0 (22 December 2026, signed APK and checksum
  attached). CI, the Release workflow and the debug-APK workflow all passed on that
  commit. No commit has been made since.
- **Every remote branch was compared with `master` through GitHub's compare API.** Four
  have commits that are not in `master`, and none of them should be merged:
  - `tmp/render-all` (1) and `tmp/render-sets` (2): throwaway branches that only gave the
    Screenshots workflow a push trigger.
  - `feat/hat-fit-app` (1, October): an abandoned work-in-progress commit; hats were
    retired by `feat/hide-hats`, which is merged.
  - `fix/quantitative-evidence-answer-type` (1, June, v1.8.1): pull request #1, still
    open, 366 commits behind. The generator it patches has been rewritten since. Close
    the pull request; do not merge it.
- **A shallow clone miscounts.** `git rev-list --count origin/master..origin/<branch>` in
  a cloud workspace reported 50 to 125 "unmerged" commits on a dozen October branches
  that are in fact fully merged, because the clone's history stops at v2.3.0. Ask GitHub
  (`gh api repos/<owner>/<repo>/compare/master...<branch> --jq .ahead_by`) before
  believing a count.
- **Notes that had lived only in a workspace are now in the repository:** the source
  checks of 16 December for Environmental Science, Computer Science Principles and the
  literary terms, Macro and Micro, European History (first pass) and the AP Lit texts'
  publication dates are in `docs/fact-checks/dec16-*.md`, with a line each in
  `docs/fact-checks.md`. They describe the content as it was at v3.5.0 and v3.6.0.
- **Not rechecked that day:** the list below was written two days earlier by the session
  that did the work, and was not gone through again item by item. The roadmap's account
  of what each course draws was compared with the generator modules present
  (`physics_figures.py`, `stats_figures.py`, `env_figures.py`, `map_figures.py`) and
  agrees.

## Where things stand

- 23 exams (SAT, PSAT, PSAT 8/9, ACT, 19 AP courses), all passing the validator.
- The app builds, installs and passes its tests in CI; the Release workflow publishes a
  signed APK on every push to `master` that carries a new version.
- `docs/release-readiness.md` is the checklist for calling a version ready. Its verdict
  is still "not yet ready": one line needs a person with a phone.
- `docs/fact-checks.md` is the ledger of what was checked against a source, what was
  changed, and what could not be confirmed.
- `docs/gap-report.md` (and one file per exam in `docs/gaps/`) compares each exam with
  its official specification and gives an order of work.

## What is left, in the order I would do it

### 1. A blind second reading of the hand-written sets: done (v3.15.4)

All 610 questions were answered blind and all 610 agreed with the key; six other flaws
were found and fixed. The record and its limits are in `docs/second-reading.md`. The
reader was another Claude session, so a teacher's reading would still add something. Use
`tools/dev/blind_sheet.py` for any new hand-written set.

### 2. The rest of the fact check: done (v3.19.0)

Every row of the old table has its notes in `docs/fact-checks/` (`fact-us.md`,
`fact-world.md`, `fact-terms.md`, `fact-scenes.md`) and a line in `docs/fact-checks.md`.
Each file ends with what was not found or not looked up; those lists are what is left, and
nothing on them has been found wrong. One tell remains in the two histories: the right
description, cause or effect is almost never the shortest option (3 to 7%), though the
rule asks for 20 to 30%.

### 3. A person uses it on a phone (closes line 6)

Only the owner can do this. Install the latest release, take one ACT English essay,
one ACT Science set, one SAT Reading and Writing module, one AP lesson, one AP history
practice test and one free-response task with documents, and report
anything hard to read, scroll or tap. The emulator smoke test
(`.github/workflows/device-smoke.yml`) now also draws the ACT set and essay screens;
it does not replace a hand on a screen.

### 4. The content gaps in `docs/gap-report.md`

Follow "A suggested order of work" there. Done since: ACT Science at the test's six sets
(v3.16.0); data questions for five AP courses (v3.17.0); reasoning questions for four
(v3.18.0); 405 more SAT short texts, source sets for the three histories, questions of
several steps, and free-response tasks for every AP course (v3.19.0). The largest open items,
in the order I would take them:

1. Lessons for the hard tier: nothing yet teaches how to plan a problem of several steps.
2. A PSAT and PSAT 8/9 that differ from the SAT in more than length.
3. Several data questions on one study (Biology, Chemistry, Psychology, Government), and
   images or maps as history sources.
4. More history source sets: 24 a course is two practice tests.
5. Calculator-active items for the calculus courses and Precalculus, and the topics the
   per-exam reports list as missing.

Everything new that states a fact is looked up first (rule in `CLAUDE.md`).

### 5. Housekeeping the last session could not do

- Remote branches that are merged or throwaway and can be deleted by someone with write
  access through the GitHub site: `tmp/render-sets`, `tmp/render-all`, `ci-screenshots`
  (regenerated by the Screenshots workflow), every `content/*`, `agent/*`, `feat/*`,
  `feature/*`, `fix/*`, `chore/*`, `docs/*` and `integrate/*` branch (all merged, or
  abandoned as listed under "Checked at handover").
- Pull request #1 (June 2026) is open and obsolete: close it.
- The Screenshots workflow runs only by hand on `master`. To look at a new screen from
  a branch, copy the method in "Looking at a screen" below.

## Things learned the hard way

**Several writers at once (v3.19.0)**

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
