# Release readiness

A checklist for deciding whether a version is ready for a wider public release, with the
state of each line and the evidence for it. Update it at each release. "Ready" means
every line is met or the owner has accepted the exception in writing.

State at v3.15.2 (21 December 2026). **Verdict: not yet ready by the owner's own rule.**
Lines 3 and 6 are open; the rest are met or met with a stated limit.

| # | Requirement | State | Evidence and limits |
|---|---|---|---|
| 1 | It builds, installs and passes its tests | Met | CI on every branch and on `master`: `dart format`, `dart analyze`, content validation, bundle freshness, the Flutter test suite. The Release workflow signs and publishes the APK. |
| 2 | No known wrong answer key | Met, with a limit | Every error the December evaluation confirmed by re-test is fixed and guarded by a test (`tools/tests/test_report_fixes.py`): E1 to E7, E9, E10, and from E8 the tense families, the concession rows, and the named History, Language, Human Geography, Biology and Psychology items. The validator passes for all 23 exams and the audits find no failure on the SAT and ACT. Limit: no second reader has answered the hand-written sets blind (short texts, ACT essays, ACT Science sets, the later AP Literature texts). Three items a reader called arguable were left as they are: `aplang-lang-lang-organization-medium-q08`, and `apeuro-eu-eu-absolutism-hard-q07` and `-nationalism-hard-q07`, where the "result" restates the development. |
| 3 | Facts are looked up, not written from memory | **Open** | Checked against sources and recorded in `docs/fact-checks.md`: the SAT-suite short texts, the ACT essays, the ACT Science sets. Checked earlier, with the limits in `docs/roadmap.md`: AP Environmental Science, Computer Science Principles, Macroeconomics, Microeconomics, European History. Checked in part (v3.15.1): AP Psychology and AP Biology definitions against OpenStax glossaries (about two thirds of each table appear there; all agree), the years of all 112 dated AP World History events (one changed) and all 148 dated AP U.S. History events (none changed), AP U.S. Government definitions, cases and documents (none changed), and the checkable third of AP Human Geography's definitions (one example cut down). AP Chemistry's 68 concept questions were checked in v3.15.2 (none contradicted). **Not checked claim by claim:** the example situations in the concept courses and the causes and effects in the two history courses; the general statements in the reading passages that carry no name, date or figure (the 84 single passages were checked in v3.15.1 and 29 corrected; the long passages were checked afterwards with no change; two details remain unconfirmed and are listed in the ledger). The paired texts and the AP English Language passages state no checkable facts. The calculus, precalculus, statistics and physics courses are computed, not recalled, and are covered by tests. |
| 4 | Each exam looks like the real one | Partly | Section sizes, timing, option counts and practice-test shares follow the official pages (`docs/gap-report.md`). ACT English is five essays; ACT Science opens with two passage sets; the SAT suite has 186 short texts. Open in the report: more short texts and graphs in SAT Reading and Writing, PSAT scope, a harder hard tier, sources and data for the AP exams, free-response practice. |
| 5 | Every screen has been looked at as drawn | Met, with a limit | New screens are rendered headlessly from the real app in CI (`test/screenshots/`, the Screenshots workflow) and looked at; the Science-set and essay screens were redrawn and checked for v3.15.0. Limit: rendered images, not a phone. |
| 6 | Someone has used it on a phone | **Open** | No one has used a recent version on a physical device. The emulator smoke test (`device-smoke.yml`) was last run before the set and essay screens existed. |
| 7 | It says what it is | Met | The About screen states that the content is original and that the app is not affiliated with the College Board or ACT, Inc. Score estimates are labeled approximate. |

## What would close the open lines

- Line 3: a source check of the courses still named there, one at a time, each entered
  in `docs/fact-checks.md` (the method that worked: a course's definitions against a
  textbook glossary page, and dates against Wikipedia's century pages); then the
  reading passages.
- Line 6: the owner, or anyone, takes one practice section of each of ACT English and
  ACT Science on a phone and reports what is hard to read or to scroll.
- Line 2's limit: a blind second reading of the hand-written sets (the method used for
  the first 216 AP Literature questions).
