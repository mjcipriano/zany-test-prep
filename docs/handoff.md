# Handoff: where the project stands and what to do next

Written at v3.15.3 (21 December 2026) for whoever picks the work up next, person or
agent. Read `CLAUDE.md` first for the working rules; this file is the to-do list and
the things learned the hard way. Keep it current: strike an item when it is done and
say where the evidence is.

## Where things stand

- 23 exams (SAT, PSAT, PSAT 8/9, ACT, 19 AP courses), all passing the validator.
- The app builds, installs and passes its tests in CI; the Release workflow publishes a
  signed APK on every push to `master` that carries a new version.
- `docs/release-readiness.md` is the checklist for calling a version ready. Its verdict
  is still "not yet ready": one line needs a person with a phone, one limit needs a
  reader who has not seen the answer keys, and part of the fact check is unfinished.
- `docs/fact-checks.md` is the ledger of what was checked against a source, what was
  changed, and what could not be confirmed.
- `docs/gap-report.md` (and one file per exam in `docs/gaps/`) compares each exam with
  its official specification and gives an order of work.

## What is left, in the order I would do it

### 1. A blind second reading of the hand-written sets (closes the limit on line 2)

Why it matters: these sets were written and keyed by the same author, so a wrong or
second-right answer can survive every automated check. Why it was not done: it needs a
reader who has not seen the keys or explanations. The author cannot be that reader.

- What to read: the SAT-suite short texts (`short_texts.py`, `short_texts2.py`, 186
  texts), the ten ACT essays (`act_essays.py`, 100 questions), the six ACT
  Science sets (`act_science_sets.py`, 36 questions), the AP Literature texts added
  after the first 216 questions (`lit_texts2.py`, `lit_reading2.py`).
- How: give a fresh agent each stimulus, prompt and the options only, in shuffled
  order, with no key. It answers and marks any item where two options look defensible
  or none does. Compare with the key. Every disagreement is read by a third pass and
  either the question is fixed (add a guard to `tools/tests/test_report_fixes.py`) or
  the reason the key stands is written down.
- Done when: every set has been answered blind and the disagreements are closed and
  listed in `docs/fact-checks.md` or a new `docs/second-reading.md`.

### 2. The rest of the fact check (closes line 3)

Why it was not done: what remains is several hundred separate lookups with no single
page to check them against, and the first passes went to the claims most likely to be
wrong (dates, figures, named people and studies). None of what remains has been found
wrong; it has not been looked at.

| What | Where | Size | Suggested source |
|---|---|---|---|
| Terms the glossaries lacked | `psych_gen.py` (about 50 terms, named in the ledger), `bio_gen.py` (about 45; fetch OpenStax *Biology 2e* key terms for chapters 13, 17, 18, 46 first) | about 95 | OpenStax key-terms pages, then Wikipedia |
| Plain vocabulary in Human Geography | `hug_gen.py` (about 85 definitions not yet looked up) | about 85 | an open human-geography textbook glossary, or Wikipedia one term at a time |
| Example situations | the two situation columns in `psych_gen.py`, `bio_gen.py`, `hug_gen.py`, `gov_gen.py` | about 1,000 short sentences; most are invented scenes, so first sort out the ones that state a real-world fact | the term's Wikipedia page |
| Causes and effects in history | the "what led to it" and "what followed" columns in `world_gen.py` (148 rows) and `apush_gen.py` (155 rows) | about 600 clauses | the event's Wikipedia page, one fetch per row with both clauses in the prompt |
| General statements in reading passages | `passages*.py`; only sentences with a name, date or figure were checked | 84 passages | pass the whole passage to the subject's page (see the method below) |
| Items "not found on the pages read" | listed per course in the ledger (for example the ΔG°, K and E° sign rules in Chemistry) | several dozen | a section page of the OpenStax book, not the chapter summary |

Done when: each row above has an entry in `docs/fact-checks.md` and line 3 of the
readiness checklist says "Met" with its limits.

### 3. A person uses it on a phone (closes line 6)

Only the owner can do this. Install the latest release, take one ACT English essay,
one ACT Science set, one SAT Reading and Writing module and one AP lesson, and report
anything hard to read, scroll or tap. The emulator smoke test
(`.github/workflows/device-smoke.yml`) now also draws the ACT set and essay screens;
it does not replace a hand on a screen.

### 4. The content gaps in `docs/gap-report.md`

Follow "A suggested order of work" there. The largest open items: more ACT Science
sets (six exist; a real section has six passages, so two practice tests exhaust them),
graphs with several curves, about 400 more SAT short texts, a PSAT and PSAT 8/9 that
differ from the SAT in more than length, a hard tier that is harder in kind, sources
and data sets for the AP history and science courses, and free-response practice.
Everything new that states a fact is looked up first (rule in `CLAUDE.md`).

### 5. Housekeeping the last session could not do

- Remote branches that are merged or throwaway and can be deleted by someone with write
  access through the GitHub site: `tmp/render-sets`, `ci-screenshots` (regenerated by
  the Screenshots workflow), `content/fact-check`, `content/fact-check-2`,
  `content/fact-check-3`, `chore/final-handoff`, and older `content/*` branches.
- The Screenshots workflow runs only by hand on `master`. To look at a new screen from
  a branch, copy the method in "Looking at a screen" below.

## Things learned the hard way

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

- `python3 -m unittest discover -s tools/tests -t .` (566 tests, about four minutes)
- `python3 tools/validate_content.py` (must report all 23 exams passing)
- `python3 tools/audit/automated_checks.py --exam sat` and `--exam act`
- There is no Dart SDK in the cloud workspace. Dart is checked only in CI (about nine
  minutes a cycle), so write it to pass `dart format` the first time: anything that
  fits in 80 columns is joined onto one line; a collection literal that contains
  another always splits; one argument per line when a call does not fit.

**Releases**

- A push to `master` with a version that has no tag publishes a release. Bump
  `pubspec.yaml` and `lib/core/app_info.dart` together. Never push tags by hand.
- The owner's standing instruction in December 2026 was to release each finished round
  without asking. Ask again before assuming it still holds.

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
