# PROGRESS — Zany Test Prep (offline SAT, PSAT, ACT and AP app)

> Living handoff doc. Any agent can read this and continue. Update it as you go.
> Original spec lives in [PROMPT.md](PROMPT.md). Repo: https://github.com/mjcipriano/zany-test-prep

## How to get a working environment

```bash
bash scripts/setup_env.sh      # one-time: mamba env + Flutter SDK + Android SDK into .tooling/
source scripts/activate.sh     # every shell: puts flutter/dart/java/sdkmanager on PATH
flutter doctor                 # Flutter + Android toolchain should be green
```

Everything project-specific is isolated:
- `environment.yml` → mamba env `zany-test-prep` (JDK 17 + python content tooling; Pillow
  is optional, used by `tools/sync_avatars.py` to downscale sprites).
- `.tooling/` (git-ignored) → Flutter 3.35.5 SDK + Android SDK 35, installed by `scripts/setup_env.sh`.

## Branch / merge workflow

Work on short-lived feature branches off `master` and push them to save. **Ask the owner
before merging to `master`**, and show rendered screenshots of what changed first: a merge
that carries a new version publishes a release. (An instruction of December 2026 to
release without asking no longer holds.)
**Releases are cut by CI:** bump `version:` in pubspec.yaml and `kAppVersion`; when the
owner has agreed and it is merged to `master`, the Release workflow runs every CI check,
builds the APK, creates the `vX.Y.Z` tag and publishes the GitHub Release (see
docs/release.md). If a check fails, nothing is published. Never push tags by hand — sandboxed
sessions cannot, and the workflow does it for you. The avatar pack repo works the same
way (`pubspec.yaml` version there → `vX.Y.Z` tag + release on merge).

## Latest state (v3.21.0)

Branch `integrate/v3.21`, 28 and 29 December 2026. Three things the owner asked for: questions for the AP topics that had
none, a review of every test with everything wrong fixed, and a log of what was checked against sources and what from
memory. Done by 27 writers and reviewers, one to a course or part, and 13 fresh readers (`docs/rounds/v3.21/`).

- **The review log.** The 101,060 questions come from 6,532 pieces: rows of facts, texts with their questions, computed
  question types, lessons, free-response tasks. Each has a review tied to its exact text. Facts: 4,188 read on a page,
  2,074 state none, 270 rest on a search summary, and nothing on memory. `docs/review-guide.md` explains it;
  `docs/reviews.md` is the summary; `tools/tests/test_review_log.py` keeps it true.
- **Topics.** `content/coverage/` lists every official topic and what tests it. All 1,186 topics of the AP courses that multiple choice can
  test have at least four questions; before, about 215 had fewer, at least 50 of them none at all. 3,536 questions written by
  hand and dozens of computed types are new.
- **Wrong keys found in released questions:** percentiles in Statistics (the course counts values at or below), shoe size and
  income "not related", ethanol "insoluble" in hexane, a line with a hole called a slant asymptote, a monarch finding in ACT
  Science, "subsequent boundary" defined as a consequent one.
- **Two right options:** 57 questions of the SAT suite and ACT Math ("0 and 6" beside "6 and 0"), and single types in most courses.
  `tools/audit/twins.py` looks for them in every exam.
- **Good English marked wrong** in the grammar types ("two miles further", "insure") is gone, and the grammar and evidence types are much
  harder to answer from the options alone: a trained guesser gets at most .45 in the evidence types, but still up to .72 in some grammar
  types and .82 in a few punctuation types, where chance is .25 (`tools/tests/test_rw_tells.py`).
- **Five answer choices** in Human Geography, Macroeconomics and Microeconomics, as in their course descriptions.
- **Notes on wrong answers** say what the wrong term means or which slip leads there; several thousand stock notes are gone.
- **Hard math lessons of their own** in every skill of the SAT and the PSAT, in 17 of 19 of the PSAT 8/9 and in 7 of 30 of ACT Math; 28 new SAT-suite math types,
  most of them asking the student to read a graph.
- **Paired texts** of the SAT suite keep to the official 150 words.
- **Read blind** by sessions that had not written them: about 11,400 questions of what is new or rewritten. The readers disagreed with the key
  eight times: one was a real flaw (fixed), in the others the key was right. More usefully, they doubted several hundred pieces, which
  were then improved.

## Earlier: v3.20.1

Branch `fix/table-questions`, 28 December 2026. One fault, found while old branches were being
looked through. The SAT and PSAT questions that ask which fact in a table goes against a claim
(`qe_undermine`, `qe_contradict_year`) could all be answered without the table: in 559 of 559 the
right answer was the only option that moved against the claim. Now at least one wrong option does so
too and misreads the table, and columnists claim falls as well as rises.
`tools/tests/test_table_claims.py` reads every option back against the table. The best simple rule
for guessing scores about 0.4 (chance 0.25, before 1.00). The rebuild also drew other SAT and PSAT
questions of the same families again, since they share one random sequence. All old branches are
deleted; `master` and `ci-screenshots` remain.

## Earlier: v3.20.0

Branch `integrate/v3.20`, 27 December 2026. A review of the work of December, then everything it
proposed, by many helpers at once, each on a branch of its own.

- **Checks.** CI had hidden failing Python tests since v3.6.0 (a pipe into `tail`); fixed, with the
  tests in parallel (`tools/dev/run_tests.py`). Releases wait for CI. The answer-key audit covers
  all 23 exams, the lessons and the free-response tasks (`tools/audit/claims.py`) and is a CI step.
  It found one wrong key (Chemistry, 250 K for 260 K), "25/2π" printed for 25π/2 and wrong signs in
  explanations. 2,575 slips of text ("1x", "23th", "1 years") are gone and swept for.
- **App.** Home loads from a small file and the practice bank follows, off the UI thread (SAT home
  on an emulator 1.2–1.5 s, now 0.5–0.6 s). Free-response writing is saved while typing goes on.
  Leaving a practice test asks first. Reference sheets, picture sources, a credits page.
- **PSATs of their own.** No question shared among SAT, PSAT and PSAT 8/9; scope and weights from the
  framework; 115 new texts; the Selection Index.
- **Typed answers** are a quarter of SAT-suite math, 11 of 44 in every practice test.
- **Grammar.** The shortest option is no longer the likely answer; no comma-pair option that a
  teacher could defend.
- **AP lessons.** Every hard lesson in all 19 courses teaches how to plan its problems (580 screens).
- **AP histories.** 30 more source sets each (54), with 26 pictures and eight maps of the past; a
  practice test is eighteen sets and one question.
- **AP English.** Language: 12 passages and 9 drafts of the exam's length. Literature: 19 texts, five
  of them written for the app.
- **Read blind** by sessions that had not written them: AP Literature 216, AP Language 240, PSAT 115,
  the histories 270; no key was wrong, and the readers' doubts led to well over a hundred
  rewordings (`docs/second-reading.md`).

## Earlier: v3.19.0

Branch `content/big-projects`, 22 December 2026. Written by many agents at once, each in its
own module, and read again by others (`docs/handoff.md`, "Several writers at once").

- **Free response for all nineteen AP courses**: 100 tasks (`frq_*.py`), each with the exam's
  point structure as a checklist, a model answer and, in economics, drawn graphs. New screens
  (`lib/features/free_response/`): a list by kind, a clock, sources that fold, drafts that are
  kept, and scoring by the student. 20 XP a task a day whatever the score.
- **Source sets for the three histories**: 24 each, three questions a set
  (`history_sets_*.py`). A practice test opens with twelve.
- **405 more SAT short texts** (`short_texts3_*.py`), 50 of them with a table, bar chart or
  line graph; the total is 591.
- **1,184 questions of several steps** in the hard tiers of twelve exams (`hard_*.py`). The
  harder second math module of the SAT suite takes 4 to 6, ACT Math 8, eight AP courses 6 to 8.
- **The fact check is finished** (`docs/fact-checks/`): about 170 statements reworded, 75 wrong
  causes and effects replaced because a historian could defend them.
- **Test dealing**: passage sets are chosen by the shares a module still needs.

## Earlier: v3.18.0

Branch `content/reasoning`, 22 December 2026.

- **524 reasoning questions**: AP Physics 1 (204), Microeconomics (112), Macroeconomics
  (115) and Computer Science Principles (93): `ap_reason*.py`. Practice tests set aside 14,
  18, 18 and 12 for them. 13 lessons' skills gained a screen on the method. No earlier
  question changed.
- **Checked by another route** (`test_ap_reason.py`): each formula against numbers found
  another way, each scaling exponent against its printed law, most cause-and-effect chains
  against a solved market, every table by brute force, every program by running it. This
  found a hiring question whose best answer was to hire no one; fixed.
- The chains that are not one market (crowding out, exchange rates, long-run adjustment)
  were checked by reading only.

## Earlier: v3.17.0

Branch `content/ap-data`, 22 December 2026.

- **900 questions on tables, graphs and diagrams** for AP Biology (207), Chemistry (171),
  Psychology (213), Government (147) and Human Geography (162): `ap_data*.py`. 23 lessons'
  skills gained a screen on the method their data questions need. No earlier question
  changed except where "stereotype threat" is defined.
- **Practice tests of those courses set a share aside for them** (27, 20, 24, 18 and 18).
  The app's assembler now counts set-aside questions toward their units' shares; before,
  the last units of a course would have been squeezed out. AP CSP's eight two-answer
  questions gain from the same fix.
- **Every key that follows from the numbers was worked out twice**: `test_ap_data.py`
  reads the stored table or figure and recomputes it. That and a reading of samples found a
  poll with −2% undecided and a 50–50 Senate keyed as a majority; both fixed.
- 11 of the 14 definitions left open were confirmed; one was softened.

## Earlier: v3.16.0

Branch `content/science-sets-2`, 22 December 2026. The owner said to merge and keep
releasing finished rounds during this session.

- **Six more ACT Science sets, 36 questions** (`act_science_sets2.py`), the first with line
  graphs of two or three curves and bar charts. Twelve sets in all.
- **The Science practice section is six passages** in the test's mix (two Data
  Representation, three Research Summaries, one Conflicting Viewpoints) and four single
  questions; two sections pass without a repeat.
- Read blind before release by a second reader: 36 of 36 agree, three wordings changed.

## State at v3.15.4

Prepared on the branch `content/second-reading` on 22 December 2026.

- **Blind second reading done** (`docs/second-reading.md`): 610 hand-written questions
  answered without the keys, 610 in agreement. Six flaws noticed along the way are fixed
  and tested: three ACT essay items, one AP Literature stem, two SAT-suite short texts.
- **Fact check:** all but 14 of the Biology and Psychology terms the glossaries lacked
  are now confirmed; the crystallized-intelligence definition was cut down to its source.
- `tools/dev/blind_sheet.py` makes a sheet without keys and compares answers.
- **Not done.** The 14 terms, the example situations, causes and effects in the two
  history courses, general statements in passages, use on a phone, the content gaps. The
  second reader was a Claude session, not a teacher.

## State at v3.15.3

Released from the branch `chore/final-handoff` on 21 December 2026. A tidy-up release.

- The last two unconfirmed details in the reading passages were cut. Two AP European
  History "result" questions now ask for a real consequence.
- The device smoke test draws the ACT Science-set and essay screens and was rerun.
- `docs/handoff.md` is new: what is left, in order, why each item is still open, how to
  do it, and what was learned. The helper scripts that lived outside the repository
  are now in `tools/dev/`.
- **Still open** (all in the handoff): a blind second reading of the hand-written sets;
  the rest of the fact check; a person using the app on a phone; the content gaps in
  `docs/gap-report.md`.

## State at v3.15.2

Released from the branch `content/fact-check-3` on 21 December 2026.

- **The source check is finished as far as one pass can take it** (`docs/fact-checks.md`).
  The nine long passages, the paired texts and the AP English Language passages were
  covered; AP Chemistry's 68 concept questions were checked (none contradicted); and
  eight of the ten details left open in v3.15.1 were either confirmed from a better
  source or rewritten to what a source supports.
- **Still open.** Two details (William Farr, the sixteen drivers); terms the glossaries
  lack; example situations in the concept courses; causes and effects in the two
  history courses; general statements in passages that carry no name, date or figure.
  A blind second reading and use on a phone have not happened.

## State at v3.15.1

Released from the branch `content/fact-check-2` on 21 December 2026.

- **Six AP courses checked against sources** (`docs/fact-checks.md`, second pass). AP
  Psychology and AP Biology definitions were compared with the OpenStax glossaries:
  about 95 of 148 and 85 of 129 terms appear there, and all agree. The years of the 112
  dated AP World History events were checked on Wikipedia; all agree, and one was moved
  by a year (the conquest of the Inca Empire, 1532). The 148 dated AP U.S. History
  events, the AP U.S. Government definitions, cases and documents, and about 45 AP
  Human Geography definitions were checked the same way; one example was cut down.
- **Reading passages.** The 84 single SAT, PSAT and ACT passages were checked (the
  sentences with a name, date or figure); 29 were corrected, with the questions that
  quoted them. The list, and eight details that could not be confirmed, are in
  `docs/fact-checks.md`.
- **Not done.** The paired texts and the long passages;
  Chemistry's concept parts; the terms the glossaries lack; example situations; causes and effects;
  the reading passages. The readiness checklist still says "not yet ready".

## State at v3.15.0

Released from the branch `content/fact-check` on 21 December 2026. The owner asked for
work to continue until the app is ready for release, and for facts to be looked up and
not written from memory.

- **Facts checked against sources** (`docs/fact-checks.md`). Every claim about the real
  world in the short texts, the ACT essays and the ACT Science sets was read against a
  page: about a hundred pages fetched, most of them Wikipedia, with NASA's fact sheets,
  the U.S. Forest Service, two journal pages and a California water-board table. Thirty
  items changed. The one plain error was the coin-jar auction (the average estimate is
  well below the jar's value, not near it). Others gave figures the sources do not
  support (the Dust Bowl's dates and numbers, the Erie Canal's port claim, the Panama
  Canal's mileage, the Hubble mirror, the godwit's fat, Sequoyah's demonstration) and
  were cut down to what the source says.
- **The rest of E8.** Two tense families had second right answers: a time cue such as
  "Each day" fits the past as well as the present, and after "said that" either tense is
  standard. 111 and 319 questions were rewritten with cues and anchors that fit one
  tense. Two concession rows accepted "Because". Also fixed: the Haiti pattern item
  (now the 1831 uprising in Jamaica), the Prague item, an AP Language sentence
  combination, overlapping options in Human Geography and Biology, and three Psychology
  rows.
- **Question screen.** In an essay the markers are bold and the portion the question
  asks about is tinted (`markedSpans`, `askedMarker`). The tables of a Science set have
  shorter rows, and the lake set's five-column table became two three-column tables so
  that nothing scrolls sideways. Both screens were redrawn in CI and looked at.
- **ACT lessons** gain five screens on the essay and passage-set forms.
- **Readiness.** `docs/release-readiness.md` is the checklist. Verdict at this version:
  not yet ready by the owner's rule, because seven AP courses and the reading passages
  have had no claim-by-claim source check, and no one has used a recent version on a
  phone.
- **Not done.** Those source checks. A blind second reading. The Open Offices study
  itself could not be fetched, so its figures were removed. AP Biology and Human
  Geography were largely redrawn by the overlap changes (862 of 864 and 529 of 792
  questions changed from the same tables); the validator and tests pass, but the new
  draws were not read one by one.

## State at v3.14.0

Released from the branch `content/act-science-sets` on 2026-12-19; the owner said "Go"
to a change in the question display and six Science sets.

- **A stimulus can now hold several pieces.** `"type": "set"` with a list of `parts`
  (each a passage, table or figure stimulus), shown one under another
  (`Stimulus.parts`, `Stimulus.isSet`; `_StimulusView` in
  `lib/features/lessons/question_view.dart`). The schema and `docs/content.md` describe
  it. A widget test (`test/widget/set_stimulus_test.dart`) pumps a question with an
  introduction and two tables.
- **Six ACT Science passage sets, 36 questions** (ACT report G2, a start),
  `tools/content_gen/act_science_sets.py`: Data Representation (oxygen in a lake by
  depth and season; five planets), Research Summaries (a pendulum, three experiments;
  yeast and sugar, two; insulation, two) and Conflicting Viewpoints (two students on why
  a pond's frogs declined, with a table of surveys). Each set has at least one question
  that needs two tables or two experiments, which no question in the bank did before.
- **Practice test.** The Science module has `sets: [{count: 2}]`: the section opens with
  two sets (12 questions) and fills the other 28 with single questions, dealt by the
  official shares with the sets counted. Sets not yet met come first, so six sets give
  three sections without a repeat.
- **Numbers checked by test.** `tools/tests/test_act_science_sets.py` recomputes from
  the tables every number a key rests on (differences, the interpolated values, the
  percent of saturation, the pressure ratio, the pendulum formula, the trial shared by
  two experiments).
- **No existing question changed**: compared with master, 0 changed or removed, 36 added.
- **Not done.** The new display was not seen on a device: the widget test shows that it
  builds, lays out without error and contains both tables, not how it looks. A set with
  three tables is long on a phone, and the student must scroll back up from the
  question; there is no split view. Six sets, where one real section has six passages:
  a full section of sets would be the same six every time. Tables only: no graph with
  several curves, no bar chart. No blind second reading. The oxygen-saturation and
  planet values were written from general knowledge and not looked up again; the other
  data are invented. The lessons do not teach how to read a passage set.

## State at v3.13.0

Released from the branch `content/act-essays-2` on 2026-12-19; the owner said "Go" to
the plan of more ACT essays.

- **Six more ACT English essays**, ten in all (100 questions): narratives about a
  grandmother's telescope and a community choir, informative essays on autumn leaf
  color, the quilts of Gee's Bend and the Fresnel lens, and an argument for the right to
  repair. Same form as the first four: 227 to 280 words, five paragraphs, ten questions
  in the mix 4 / 2 / 4, each letter right two or three times, NO CHANGE right twice.
  Three narratives, five informative essays, two arguments.
- **The English practice section is now five essays of ten questions**, as on the test
  (`sets: [{count: 5}]` in `content/exams/act/exam.yaml`). Each essay carries the
  official mix, so the section does too.
- **Passages not yet met are dealt first** (`TestAssembler`, new `seen` argument; the
  test screen passes the ids in `progress.questionStats`). This applies to every exam's
  passage sets, not only ACT English. With ten essays, a second English section brings
  the five essays the first did not use, if the first test was finished.
- **A wrong statement in the v3.12.0 notes, corrected here.** Those notes (and the
  message to the owner) said two essays per test would make four essays "last two tests
  without a repeat". The assembler then chose sets at random with no memory of earlier
  tests, so a second test would usually have repeated an essay. It is true only from
  this version on.
- **No existing question changed**: compared with master, 0 changed or removed, 60 added.
- **Not done.** No blind second reading of the essays. Facts about leaf pigments, Gee's
  Bend (the 2002 exhibition in Houston and New York) and Fresnel (first lens at the
  Cordouan lighthouse in 1823) were written from general knowledge and not looked up
  again. The lessons do not yet teach the add, delete and placement forms. A third
  English section repeats essays. Portions are marked with numbered square brackets, not
  underlined, and were not looked at on a device. The `seen` ordering was not run
  locally (no Dart SDK); it is covered by a unit test in CI.

## State at v3.12.0

Released from the branch `content/act-essays` on 2026-12-19, under the same word from
the owner.

- **ACT English essays** (ACT report G1, a start). `tools/content_gen/act_essays.py`
  holds four original essays of 252 to 280 words: a narrative about a first job in a
  bakery, an informative essay on Marie Tharp and the Mid-Atlantic rift, an argument for
  replacing part of a lawn with native plants, and an informative essay on Sequoyah's
  syllabary. Each has ten questions in the official mix (4 Conventions of Standard
  English, 2 Knowledge of Language, 4 Production of Writing), 40 in all. Sixteen are
  Production of Writing in forms that single sentences could not carry: whether to add a
  sentence, whether to delete one, where a sentence belongs, the best conclusion, the
  most specific evidence, a transition between sentences of a paragraph, and whether the
  essay meets a stated goal.
- **How they are shown.** Every question keeps the whole essay as its stimulus, with
  tested portions marked `[3: wording as written]` and points in the text marked `[3]`.
  The app needed no change: the essay is an ordinary passage stimulus.
- **Practice test.** The English module in `content/exams/act/exam.yaml` has
  `sets: [{count: 2}]`: the section opens with two essays (20 questions) and fills the
  other 30 with single questions, dealt by the official shares with the essays counted.
  (These notes first said that four essays would then "last two tests without a
  repeat"; that was wrong, see v3.13.0.)
- **No existing question changed**: compared with master, 0 changed or removed, 40 added.
- **Not done.** Four essays, where a full section on the real test has five scored ones;
  a third practice test repeats essays. No blind second reading: each key rests on the
  author's reading, checked by reading each essay with all right answers in place. Facts
  about Tharp and Sequoyah were written from general knowledge and not looked up again.
  The lessons do not yet teach the add, delete and placement forms. Tested portions are
  shown in square brackets with a number, not underlined, and were not looked at on a
  device.

## State at v3.11.1

Released from the branch `content/act-english` on 2026-12-19, under the same word from
the owner.

- **A second right answer removed from 19 agreement questions** (ACT report G8). The hard
  tier of `rw_gen.sva_of_phrase` asks for the present perfect and offers the simple past
  as a wrong answer. One of its three time phrases was "for several years", with which
  the simple past is also correct English. All three phrases now begin with "since"
  (2019, last spring, the renovation), and the notes say why. Rewritten: SAT 14, ACT 3,
  PSAT 1, PSAT 8/9 1; another 54 questions of the family changed in their notes only. No
  other question changed, and none was added or removed.
  `tools/tests/test_report_fixes.py` (`PresentPerfectAgreementTests`) checks the family
  and the generated content.
- **Not done.** The family's sentences are still stiff ("arrived late during the festival
  since last spring"); only the fault in the key was fixed. The rest of E8 is open.

## State at v3.11.0

Released from the branch `content/short-texts-3` on 2026-12-19, under the same word from
the owner ("fix and fill the gaps, release right after, dont wait"; then "Keep going").

- **A second batch of 87 SAT-suite short texts** (`tools/content_gen/short_texts2.py`):
  18 blanks for the most precise word, 12 logical completions, 12 findings that support
  or weaken a claim, 12 on main idea, purpose, structure and the function of one sentence
  (five are short scenes of original fiction), and 9 sets of notes asked for two goals
  each. 186 short texts in all on the SAT and PSAT, 123 on the PSAT 8/9.
- **Paired short texts in the test's form.** 15 pairs, each text 33 to 60 words, asked
  as "Based on the texts, how would ... (Text 2) most likely respond to ... in Text 1?",
  with two "would agree" questions, one on a difference and one on which part of an
  argument is challenged. The 42 older cross-text questions summarize opinion debates;
  these are the first in the current stem. They use the existing `paired_passages`
  stimulus, so the app needed no change.
- **Lessons name the forms.** SAT, PSAT and PSAT 8/9 lessons for inferences, command of
  evidence, text structure and purpose, and cross-text connections each gain one screen
  ("Complete the text", "Support or weaken", "Poems, stories, one sentence", "How would
  they respond?"). The ACT shares those cards and does not get the screens
  (`Builder.build_lessons`; a test checks both).
- **No existing question changed.** The second batch is dealt after the first from the
  same stream: compared with master, 0 questions changed or removed, 87 added on the SAT
  and PSAT and 58 on the PSAT 8/9.
- **Balance.** Right answer longest / shortest, both batches together: blanks 0.27 /
  0.16, completions 0.19 / 0.11, findings 0.27 / 0.06, ideas 0.19 / 0.10, notes 0.23 /
  0.10, pairs 0.20 / 0.13. The first draft of the pairs had the right answer longest in
  11 of 15; wrong answers were lengthened with specific detail.
- **Repeats caught.** Four items of the first draft repeated topics of the first batch
  and were replaced; the rule is now in `docs/question-rules.md`.
- **Not done.** No blind second reading of either batch: each key rests on the author's
  reading. Facts were written from general knowledge and kept to well-established ones
  (the ice trade, the 1790 census, wood frogs, Sahara dust, the dodo, the island of
  California, private lighthouses, the Rosetta Stone, the Gutenberg Bible, the bar-tailed
  godwit, Hubble's repair, Phillis Wheatley); none was looked up again for this batch.
  Researchers and studies named in the items are invented, though several follow the
  shape of well-known findings. Not rendered on a device. Still no drama, no excerpts of
  published prose, and no bar or line graphs in Reading and Writing.

## State at v3.10.1

Released from the branch `content/short-texts-2` on 2026-12-18, under the same word
from the owner as v3.10.0.

- **Fifteen poems as SAT-suite short texts.** The poems are those already held,
  checked against their first publication and credited for AP Literature
  (`lit_texts.py`, `lit_texts2.py`): Hughes, Rossetti, Whitman, Shelley, Frost, Dunbar,
  McKay, Dickinson, Keats, Shakespeare, Donne, Millay, Cullen, Hopkins, Herbert; 82 to
  144 words; used whole and unchanged under the same credit lines. Each has one
  question on main idea, purpose or structure. Tests check that each text is the held
  one, that its year is within the public domain, that the older credit lines match AP
  Literature's, and that every phrase quoted in a note is in the poem word for word
  (three were corrected for capitals before the first build). Length: right answer
  longest in 2 of 15, shortest share 0.17.
- 99 short-text items in all: 99 on the SAT and PSAT, 65 on the PSAT 8/9.
- **Not done.** As for v3.10.0: no blind second reading; no drama or prose fiction; the
  questions on the Frost and Hopkins poems rest on the standard readings of them.

## State at v3.10.0

Released from the branch `content/short-texts`, merged at the owner's word ("fix and
fill the gaps, release right after, don't wait"; then "keep going") on 2026-12-18.

- **Short texts in the SAT suite's current forms** (`tools/content_gen/short_texts.py`,
  gap report SAT G2 and G3). 84 hand-written single-question items: 24 texts with a
  blank for the most logical and precise word, 15 texts to complete logically, 12
  claims with a finding that would support or weaken them, 9 on main idea, purpose and
  structure, and 12 sets of research notes each asked for two goals (wrong answers are
  accurate sentences from the same notes that miss the goal). Texts run 25 to 71 words.
  Each item states its tier and goes to the practice bank of its skill from its own
  random stream (`ExamPlan.short_texts`, `Generator.build_short_texts`), so no existing
  question changed: 84 new on the SAT and on the PSAT, 56 on the PSAT 8/9, which leaves
  out the hard ones. Rhetorical synthesis goes from 33 questions to 57.
- **Length.** The first draft had the right answer longest in 60 to 100% of items in
  four of the six skills, as the rules predict. After rewriting wrong answers with
  specific detail: longest share 0.20 to 0.33 by skill, shortest 0.00 to 0.15.
  `tools/tests/test_short_texts.py` holds each form at chance plus 0.08 and checks
  shape, text length, blanks, distinct options, that no wrong answer is another
  item's right answer, and that every figure and name in a notes option is in the
  notes.
- **Facts.** Real-world statements were written from general knowledge and kept to
  well-established ones (for example the 1854 cholera map, the 1977 vent communities,
  the Molasses Flood figures, Katherine Johnson's career). They were not looked up
  again one by one. People who are not historical figures are invented.
- **A practice-test share may name a skill.** In SAT, PSAT and PSAT 8/9 Reading and
  Writing, Craft and Structure, Information and Ideas and Expression of Ideas are now
  divided evenly among their official skills (Command of Evidence split between textual
  and quantitative). Before, a module's Information and Ideas questions were about six
  in seven quantitative-evidence items, because that skill holds 1,572 of the domain's
  1,839 questions. A 27-question module is now 3 words in context, 3 structure and
  purpose, 2 cross-text, 2 main idea, 2 inference, 1 textual and 1 quantitative
  evidence, 7 conventions, 3 synthesis and 3 transitions. The framework gives no
  weights below the domain; the even split is the app's choice and is said so in
  `exam.yaml`. Concision, which is not a skill of the test, no longer appears in
  practice tests.
- **Not done.** No second reader answered the new items blind (the practice used for AP
  Literature), so each key rests on one author's reading. Lessons do not yet teach the
  new forms by name. No verse, drama or public-domain literature, and no bar or line
  graphs in Reading and Writing. About 500 more short texts to reach the report's
  figure. Everything else listed under v3.9.0.

## State at v3.9.0

Released from the branch `feat/test-weights`, merged at the owner's word ("fix and fill
the gaps, release right after, don't wait") on 2026-12-18.

- **Practice tests are dealt by the official weights** (gap A of the report). A module in
  `exam.yaml` may carry `shares`, the weight of each section of its domain; the assembler
  (`lib/domain/services/timed_test.dart`) deals each section its share by largest
  remainder, in the module's difficulty mix on adaptive tests, makes up a short section
  from the others, and shows the questions mixed. Without `shares` nothing changes. Set
  for SAT, PSAT and PSAT 8/9 (the four content domains of each section; PSAT 8/9 Math has
  its own weights), ACT English, Math and Science (midpoints of ACT's ranges) and 17 AP
  courses (`UNIT_WEIGHTS`, midpoints of each unit's range). Before, an SAT Reading and
  Writing section was about 44 grammar questions of 54; now 14. Dart unit tests cover a
  linear module, an adaptive pair, a short section and the settings parser; a tooling
  test checks that every share names a real section and that the bank can fill it.
- **AP Statistics: chi-square tests for two-way tables** (Topics 3.14 and 3.15), a new
  skill `stat_chi_square` with a lesson and 72 questions: expected counts, a cell's
  contribution, the large-counts condition judged on expected counts, degrees of
  freedom, independence against homogeneity, the null hypothesis, conclusions, the
  meaning of the P-value, the cell that contributes most. Every answer is recomputed in
  `tools/tests/test_report_fixes.py`. The course is now 1,220 questions.
- **SAT, PSAT and ACT: a practice bank for circles, right triangles and trigonometry.**
  These three skills had 24 lesson questions each and no bank, so about one practice
  test in five met one of them. Each now has 60 a tier (40 on the PSAT) from its
  existing seven, six and eight families, drawn from the skill's own stream
  (`SkillSpec.own_bank`), so no existing question changed: 540 new questions on the
  SAT, 360 on the PSAT, 540 on the ACT. The PSAT 8/9, which does not test circles or
  trigonometry, keeps them as lessons only. The answer-key audit passes for all three
  exams; fourteen samples were worked by hand.
- **Checks.** Tooling suite passes (521 tests); validator: 23 of 23 exams pass with no
  warnings; `automated_checks.py` reports no failures for SAT, PSAT and ACT. Flutter
  tests run in CI.
- **Not done.** Everything else in `docs/gap-report.md`: the reading, passage, source and
  data content (C), reasoning families and a real hard tier (B, D), missing topics (E),
  PSAT scope (F), free-response substitutes and calculator pools (H), the rest of E8.

## State at v3.8.1

Released from the branch `fix/report-errors`, merged at the owner's word ("fix and fill
the gaps, release right after, don't wait") on 2026-12-18. It carries the gap report
(below) and the first fixes from it.

- **Wrong keys.** Radical equations with two solutions keyed as one (41 questions in
  SAT, PSAT, PSAT 8/9 and ACT): the valid root is now at least two above the boundary.
  Precalculus "linear" tables are built from one slope. Calculus options no longer write
  one value two ways (`ep()` for powers of e; whole coefficients without brackets; the
  arc length wrong answer for y = eˣ). A Statistics interval whose end prints as 0 is
  drawn again. "Exceeds by the greatest amount" tables always have a positive difference.
- **Give-away.** The two-situation form in the eleven concept courses is a two-by-two
  grid: 673 of 673 questions could be answered from the options before, none now. Only
  those questions changed in these courses.
- **Typed answers.** A long decimal rounded or cut off to fill the field is accepted
  (0.2778, .2777, 0.277 and 0.278 for 5/18), as on the real tests. Dart, with unit tests.
- **Out of date.** ACT Math has four options (14,652 questions regenerated). AP U.S.
  Government has the four documents required from 2026-27, with quotations checked, plus
  the Declaration of Independence and free enterprise. AP Statistics lost the two
  families on transforming and combining random variables and gained `rv_table_prob`
  and `rv_meaning` (probabilities from a distribution table, conditional included; what
  the mean and standard deviation say in context); its lesson card was rewritten.
- **Smaller.** The 1861 map description keeps the territories out of the state groups.
  American spelling in what the generators write and in the exam descriptions. Three
  concept rows with doubtful keys rewritten (fertility; ligand; phosphorylation cascade).
- **Checks.** Tooling suite passes (511 tests with the 12 new ones); validator: 23 of 23
  exams pass with no warnings; a recount of every error in the report over the
  regenerated content finds none. Preview fixtures regenerated for the spelling change;
  the figures themselves did not change, and were not rendered again.
- **Not done.** The rest of E8 (about 250 doubtful keys from single readers), practice
  test quotas, and every content gap in the report. Probability options above 1 can
  still occur in older Statistics families that do not pass `prob=True`.

## Gap evaluation (after v3.8.0, 2026-12-18)

Written on the branch `docs/gap-report`, merged with v3.8.1. Twenty-three independent evaluators, one per
exam, each compared the content with the specification in force for the next sitting and
wrote a report (`docs/gaps/<exam id>.md`); `docs/gap-report.md` draws them together:
errors to fix first (wrong keys in four generator families, a give-away in all 673
two-situation questions, a typed-answer tolerance fault), gaps that run across exams,
and a suggested order of work. Docs only: no content, code or version changed, and
the first fixes are in v3.8.1 (above).

## State at v3.8.0

Released from the branch `content/diagrams-and-maps`, merged into `master` at the owner's
word on 2026-12-18.

- **Diagrams in AP Environmental Science.** Eight families in `env_figures.py`, in six
  topics: six food webs, an energy pyramid, the water, carbon and nitrogen cycles with
  lettered arrows, a soil profile and the layers of the atmosphere, survivorship curves on
  a tenfold scale, the demographic transition, a temperature inversion and a pyramid of a
  toxin's concentration. 82 of the 864 questions show one. A second computation
  (`tools/audit/env_figures.py`) reworks every answer from the figure with its own copy of
  each fact; each of the six mini-lessons gained a screen on reading its diagram (version
  1.1.0). The facts in the figures (the order of soil horizons and of the layers of the
  atmosphere, the steps of the nitrogen cycle) were checked against search results from
  NASA, UCAR, FAO and university pages, not against the full pages.
- **Maps in AP Human Geography.** Four families in `map_figures.py`, in Unit 1: a
  choropleth map, a dot distribution map, a map of graduated circles and an isoline map
  of an invented country, and a map of towns on a grid with a scale bar and a north
  arrow. They ask for a class, a count, what the map does and does not support, a number
  from dots, a share, a direction, a distance along and across the grid, the scale as a
  ratio, and the kind of map with its use and its weakness. 26 of the 72 questions of
  Unit 1 show a map (version 1.4.0). The maps are diagrams made of the existing elements,
  so the app's drawing code did not change. A second computation
  (`tools/audit/map_figures.py`) reads each answer back from the drawing: a province's
  class from how it is filled and the key, dots counted by the outline they lie in,
  distances from where the towns stand and the length of the scale bar. The border of a
  province is drawn from what the map shows, so that two maps with the same data are one
  drawing and not two questions. Not drawn: cartograms, and maps of real places.
- **The graphs left over from 3.6.0.** Calculus: the chain rule from two graphs
  (`gd_chain_graphs`) and a second form of the Mean Value Theorem question. Precalculus:
  semi-log plots (`pg_semilog`) and tangent graphs (`pg_tangent`); the residual-plot
  question now has three right answers of mixed length. Microeconomics: the long-run
  average total cost curve (`mg_lratc`) and 2×2 payoff matrices shown as tables
  (`mg_payoff`; the payoffs are made-up numbers). Versions: Calculus AB and BC and
  Precalculus 1.4.0, Microeconomics 1.2.0, Statistics 1.4.0 (closer wrong answers in two
  dot-plot questions; the influential-point item removed from the residual plots).
- **Looked at as pictures.** The Screenshots workflow drew every new family; each picture
  was worked by hand against its key. That found and fixed: a cycle's bottom label lying
  across two boxes, a survivorship axis title lying across the label "1,000", a semi-log
  axis title doing the same, and a tangent graph whose nine tick labels ran together
  (it now shows three quarters of a period each way). In the maps: a province's name cut
  by the sloping border above it, the values of isolines printed on top of each other,
  "20" and "40 km" touching under the scale bar, and two town names written into each
  other; each is fixed, and the last has a test.
- **Checks on the branch.** 483 tooling tests pass; all 23 exams validate; a full
  regeneration of every exam changes nothing; `automated_checks.py` has no warnings for
  the six courses touched. Human Geography: right answer longest 0.25, shortest 0.16;
  wrong choices that are another question's answer 0.40 of statements and 0.88 of names
  (0.41 and 0.93 at 3.7.0: the concept tables, as before). Environmental Science: 0.02
  and 0.43 (0.02 and 0.48). The Flutter tests ran in CI on each push.
- **Gaps filled after the first report** (the owner asked for them before a release):
  - *The Statistics warning.* It was the validator's count, not the questions: a four-way
    tie for longest counted as "longest". The validator now gives a k-way tie 1/k and
    warns at a third (chance is a quarter); every course is at 0.29 or below, Statistics
    0.25. The old figure is still recorded.
  - *Official pages read in full, not as search snippets.* Physics 1: the eight units on
    AP Central match the course's. Human Geography course description: Topic 1.1 names
    reference and thematic maps and the patterns maps show (absolute and relative distance
    and direction, clustering, dispersal, elevation); it does not list kinds of thematic
    map, which come from the usual teaching of the topic. Unit 4 names the UN, NATO, the
    EU, ASEAN, the Arctic Council and the African Union; no shapes of states. About 30 to
    40% of exam questions use a stimulus. Its world-region maps are pictures the reader
    could not get text from. Environmental Science figures: layers of the atmosphere
    (UCAR), master soil horizons (FAO), the nitrogen cycle (University of Minnesota), each
    read as a whole page; nothing needed changing.
  - *European History.* The seven claims the earlier session could not confirm are listed
    only in that session, which this one cannot read. Instead all 110 developments were
    read again by a reader that did not write them, and the four number-heavy ones were
    looked up (witch trials, the Index and Galileo, the recovery under the New Economic
    Policy, the settlers who left Algeria). One changed: "some 900,000 within months"
    is now "about 800,000 within the year".
  - *AP Lit explanations.* All 216 explanations of the first eighteen texts re-read
    against text and key. A program checked the 134 quotations in them against the texts
    (all present; a test keeps it so). One explanation named something its passage stops
    short of (politics, in the scene from Wilde) and was corrected.
  - *Every new figure looked at, not a sample.* A throwaway branch (`tmp/render-all`, not
    for merging) rendered each distinct figure of this round from the generated content:
    206 in the light theme, one of every family in the dark theme, and the payoff tables
    as whole questions. Found and fixed: a payoff matrix too wide for a phone, whose last
    column was off the screen (shorter firm names and labels, and cells that read
    "$10, $70"); the key of a NATO map running into itself; letters on small states with
    a plate that hid the shading. Nothing else needed changing.
  - *A cartogram.* A fifth kind among the kinds of thematic map: six blocks whose areas
    are in proportion to population.
  - *Maps of real places.* `mf_org_map`, in Unit 4 of Human Geography: Europe, Southeast
    Asia and Africa with the members of the European Union, NATO, ASEAN and the African
    Union shaded (18 questions). Outlines are from Natural Earth, which is in the public
    domain (`tools/make_map_outlines.py` derives `content_gen/data/map_outlines.json`).
    Members were typed twice from each organization's own site, once for the questions
    and once for the check, which reads the shading and the letters back from the drawing.
    The four organizations are among the six the course description names in Unit 4.
  - *More maps of real places* (after the owner said to keep going):
    - The Arctic Council joins the four organizations, on a map that looks down on the
      North Pole; Greenland is drawn with Denmark, the member.
    - US History, Civil War topic: the United States in 1861 (`mf_union_1861`, 11
      questions). The 34 states are today's outlines with West Virginia joined to
      Virginia; the thirteen later states are one area, "Territories", with none of
      their later borders. Shaded by what each state did, or unshaded with letters:
      which state stayed in the Union with slavery, which seceded only after Fort
      Sumter.
    - European History, Cold War and contemporary Europe: the growth of the European
      Union on today's Europe (`mf_eu_growth`, 10 questions): founders, 1995, the
      eastern enlargement, the United Kingdom's exit. The course description's own words
      are that the unions "grew in size and scope"; it names Brexit.
    - Facts typed twice from official pages (arctic-council.org; the National Park
      Service and the Library of Congress for secession; the Council of the EU's
      timeline of accessions), once for the questions and once for the check.
    - Every distinct map of these three families was rendered and looked at.
  - *Still not done, and why.*
    - Maps of the past other than 1861: Europe in 1648, 1815, 1914 or the Cold War, the
      empires of World History, and US maps whose lines do not follow state borders
      (the Louisiana Purchase, the Missouri Compromise line). The outlines here cannot
      give those borders. The datasets of historical borders known to this session
      carry licences (GPL, or non-commercial use) that the owner would have to accept.
    - The United Nations: nearly every state is a member, so a map shows nothing, and
      the few outlines left unshaded (Taiwan, Kosovo, Western Sahara, Palestine) would
      be the whole question.
    - World regions: the Human Geography course description was read again for them;
      its text names no regions, so there is nothing official to check a map against.
    - The seven European History claims listed only in the other account's session.

## State at v3.7.0

- **European History checked to the end.** All 90 developments checked against sources
  and 15 corrected; 20 developments the course description expects were added (110);
  55 of the 810 wrong causes, effects and descriptions replaced, mostly because
  historians do give them; all ten source passages checked and five changed; the
  chronology questions no longer pair developments whose real dates overlap (version
  1.2.0). Limits of that check are in docs/roadmap.md.
- **Graphs and diagrams in AP Physics 1.** 28 families in `physics_figures.py`, in 15 of
  the 17 topics: position, velocity and acceleration against time; free-body diagrams on
  a floor, on a ramp, with a pull at an angle and in a vertical circle; two blocks on a
  string; force against position and time; a spring's force line; energy bar charts and
  a potential-energy curve; carts before and after a collision; a beam on a pivot;
  angular velocity and angular momentum against time; an oscillator's position and
  energy; a tank, a floating block, pressure against depth and a narrowing pipe; and
  best-fit lines through lab data. 16,800 answers worked out a second time from the
  figure (`tools/audit/physics_figures.py`); one picture of every family looked at and
  worked from the picture, all 28 agreeing with the key (version 1.3.0). Not done here:
  the course's unit list was not looked up again on the official page.
- **Graphs in AP Statistics.** Eight families in `stats_figures.py`, in six topics:
  histograms, dot plots, box plots, normal curves, the graph of a probability
  distribution, dot plots of simulated results, scatterplots, and lines of best fit with
  residual plots; about one question in ten over the course. The kinds of graph follow
  the course description that starts with the May 2027 exam (read on AP Central through
  a summarizing fetch, topic by topic): no cumulative graphs, influential points or
  transformations. A second computation (`tools/audit/stats_figures.py`) reworks every
  answer from the figure's data with the `statistics` module, numpy and the error
  function; while it was being written it caught a line that was not the least-squares
  line of its points, a fifth option that was about right in "about how many" questions,
  and "no association" plots that happened to bend. Each of the six mini-lessons gained
  a screen on reading its graph (version 1.3.0).
- **AP Lit, first 216 answer keys.** Each question was answered from its text with the
  choices shuffled and the key hidden; all 216 answers agree with the keys. Two
  questions were reworded: a *Middlemarch* key named a cause (religion) that the excerpt
  stops short of, and a Yeats question said that several closing rhymes are inexact when
  one is (version 1.1.0). The explanations were not re-read.

## State at v3.6.0

- **Graphs in Calculus AB, Calculus BC and Precalculus.** 28 graph families in
  `calc_graphs.py` and `precalc_graphs.py`: limits, continuity and differentiability from
  a graph, graphs of f', accumulation functions with semicircles, area between curves,
  Riemann and trapezoid sums, velocity graphs, the Mean Value Theorem, slope fields,
  logistic, parametric and polar curves; polynomial zeros, rational functions, sinusoids
  with ticks in multiples of pi, transformations, inverses, residuals. 16,800 answers
  recomputed from the figure data by a second method (`tools/audit/math_graphs.py`). Every
  question in the three courses was redrawn, because a course draws from one random
  stream (versions 1.3.0).
- **Macroeconomics and Microeconomics checked against sources, with nine more graphs.**
  70 third wrong definitions that repeated an earlier one and 19 near misses that were
  fair examples replaced; 13,500 calculation questions recomputed from their own text
  (one exchange-rate family had used an unrounded rate); monetary policy brought into
  line with the ample-reserves framework the course now teaches; eight terms added per
  course; new graphs for a competitive firm's cost curves, monopoly with average cost,
  monopolistic competition, externalities, a tax, a labor market with one employer,
  Lorenz curves, the Phillips curve and the market for reserves (versions 1.1.0).
- **European History, first half.** Topics 1 to 5 checked row by row against sources;
  wrong causes and effects that historians do give were replaced (version 1.1.0). Topics
  6 to 10, the source passages and the chronology pairs are still to do.
- **Previews.** `test/screenshots/math_graphs_preview_test.dart` and
  `econ_graphs_preview_test.dart` render one figure per family with its question and
  answer; each was looked at and worked from the picture.

## State at v3.5.0


- **Seven more exams (3.5.0).** PSAT 8/9 (`psat89`, the PSAT plan with its own seed and a
  240–1440 scale, `ScoreScale.psat1440`), AP Environmental Science (`apes`, `env_gen.py`),
  AP Macroeconomics and Microeconomics (`apmacro`, `apmicro`; `macro_gen.py`, `micro_gen.py`,
  which share the basic-concepts table), AP Computer Science Principles (`apcsp`; `csp_gen.py`
  and `csp_code.py`, seven program-reading families in the exam's pseudocode, shown by a new
  `code` stimulus and `CodeCard`), AP European History (`apeuro`; `euro_gen.py` on the World
  History pattern, 90 developments, each with three wrong descriptions, causes and effects in
  `wrong_euro.py`, and ten source passages) and AP English Literature (`aplit`; `lit_gen.py`,
  `lit_reading.py`, and `lit_texts.py`, eighteen public-domain texts extracted by script from
  Project Gutenberg editions, 216 hand-written questions, four term tables). 11,941 new
  questions; 91,015 in all. Practice sections follow the College Board pages read in December
  2026: APES 80 in 90 minutes, Macro and Micro 60 in 70, CSP 70 in 120, Euro 55 in 55,
  Lit 55 in 60.
- **The rules are written down (3.5.0).** `docs/question-rules.md` lists every rule from the
  content reviews, with the commands that check them; `CLAUDE.md` at the repo root points to
  it. `tools/tests/test_batch3.py` guards the new tables and sets.
- **After the owner's review of the limits (3.5.0).** Each limit first reported for this
  batch was worked on:
  - *Borrowed wrong answers.* `wrong_more.py` adds a third wrong definition and three
    near-miss situations for each of the 540 terms of the five new concept courses, so
    definition and situation questions borrow nothing. Sentence-length wrong answers
    that are another question's right answer fell from 0.33–0.49 to 0.01–0.03 (what is
    left is the "name both situations" form, whose choices are pairs of term names).
  - *Economics graphs.* A `graph` figure (labelled straight lines on numbered axes, with
    an `alt` description) and eight graph families in `econ_graphs.py`; 135 Macro and 126
    Micro questions show one.
  - *Environmental Science data.* Six table and graph families in `env_data.py`; 133
    questions show one. Maps and diagrams are still not drawn.
  - *AP CSP.* Robot-grid programs, Boolean and FOR EACH programs, six reading sets and
    two-answer questions (`csp_extra.py`); 14 topics, 966 questions, 277 with a program.
    The practice test holds one reading set, 57 single questions and 8 two-answer ones.
  - *AP Lit.* Six more texts (Whitman, Dunbar, Yeats; Mansfield, Glaspell, Joyce): 18 in
    all, 216 reading questions. The practice test deals five texts, at least two of each
    kind; AP Lang's deals two passages and three drafts.
  - *PSAT 8/9.* Tiers blended a step down and the densest third of reading passages
    left out (`tier_levels`, `reading_ceiling` on the plan); 7,015 questions.
  - *Section lengths.* AP European History (55 questions, 55 minutes) and AP Literature
    (55 questions, one hour, five sets) confirmed on AP Central.
  - *Checks.* The 90 European History dates and descriptions re-read; six passage
    claims checked on the web, two reworded (the date real wages began to rise, and what
    the chiefs of staff and the dominions said in 1938). 72 of the 216 Lit keys and 36
    regenerated Precalculus, Calculus and Chemistry questions worked again by hand, all
    correct. New screens looked at as screenshots and run on an Android emulator.
- **Checked against sources, and a figure system (3.5.0).** The owner asked for real graphs
  and diagrams, more literature, and facts checked against sources, not from memory.
  - *Figures.* `figures.py` and the app's `graph` and new `diagram` kinds: smooth curves,
    shaded regions, open and closed points, negative axes, bars, histograms, dot and box
    plots; circuits, free-body diagrams, food webs, cycles, layers, trees, pedigrees, Venn
    diagrams, networks, flowcharts, particle boxes. `validate_content.py` rejects a
    malformed figure. Reference: `docs/content.md` "Figures". No course question uses the
    new kinds yet; that is the next piece of work.
  - *AP Lit.* 24 more texts (42 in all, 504 reading questions), from Herbert to Faulkner.
    The public-domain line in the United States is now first publication in 1930 or
    earlier; each text's year and the page it was read on are in
    `tools/audit/extract_lit_texts.py`. The new sets are the practice bank; lessons keep
    the first 18 texts.
  - *AP CSP.* Every term, wrong answer and near miss read against the course description;
    10,800 generated programs run through a separate interpreter and 868 traced by hand,
    all agreeing with the keys; binary-search questions with a second defensible answer
    reworked; 16 terms added (136).
  - *AP Environmental Science.* Every definition, situation, wrong answer and number read
    against the course description and agency sources; ten answers a student could defend
    replaced; 58 third wrong definitions that repeated an earlier one rewritten; numbers
    corrected; two data families whose right answer sat at one end of the range spread
    out; 9,900 calculation questions recomputed from their own text; 24 terms added (156).
  - *Not yet checked against sources:* European History (beyond six passage claims),
    Macroeconomics and Microeconomics, and 144 of the first 216 AP Lit answer keys.
- **Measured on the new exams.** Right answer longest / shortest (chance 0.25): APES 0.23 /
  0.18, Macro 0.23 / 0.18, Micro 0.23 / 0.17, CSP 0.25 / 0.16, Euro 0.26 / 0.20, Lit 0.24 /
  0.14, Lang 0.23 / 0.15. `automated_checks.py`: 0 families with failures of 658. The PSAT
  8/9 shares the SAT families' known cues (concision, pronoun and agreement answers tend
  to be the shortest; a few math skills lean to one end of the number range).
- **Numeric answers spread by rank (3.5.0).** `ap_core.by_rank` picks three of a family's
  wrong answers so the right answer is not usually the smallest or largest, adding a plain
  slip (double, half, a decimal place; off by one for program output) only where a family
  wrote too few on one side. `ap_core.retrying` redraws when a family's numbers make two
  answers equal; four such cases turned up at 600 draws per tier that 20 draws had missed.
  Used by the four new calculation courses only.
- **Reproducible builds (3.5.0).** A chemistry family iterated over a set, so two builds of
  one commit could differ in two files; it now sorts first, and `DeterminismTests` compares
  two hash seeds. Regenerating every exam showed that Precalculus, both Calculus courses and
  Chemistry had not been regenerated since shared generator code changed in 3.4.0, and that
  five `skills.yaml` files and four practice-test intros (a stray `\n`) were stale. All were
  regenerated and bumped: Precalculus, Calculus AB, Calculus BC, Statistics, Psychology and
  U.S. Government to 1.2.0; Chemistry, Biology, World History and Human Geography to 1.3.0.

## Earlier: v3.4.0

- **AP English Language (3.4.0).** A sixteenth exam, `aplang`, in a new picker group "AP English":
  four units, ten topics, 396 questions, and a 45-question, 60-minute practice section. Three
  topics are concept tables (`lang_gen.py`: rhetorical situation and appeals, reasoning and
  fallacies, style and devices, 12 terms each). Four are reading topics on nine nonfiction
  passages written for the app (`lang_reading.py`, 108 questions) and three are revision topics
  on six student drafts with numbered sentences (`lang_writing.py`, 72 questions). Every reading
  and writing question is written by hand with its own three wrong answers; each is its own
  family function, so a lesson serves a passage's questions together, in order, and never
  repeats one. A reading lesson is 9 questions on 3 passages, a writing lesson 8 on 2 drafts;
  `Course` takes per-skill `tiers` and `bank` for this. These topics have no practice bank
  beyond their lessons. Each passage's questions carry a `passage-set:` tag, so the practice
  test deals three whole sets of twelve and then nine questions on terms (the same dealing the
  ACT Reading section uses). Essays are not included.
- **Wrong answers written for their own question (3.4.0).** History and concept courses used
  to fill wrong options with the right answers to other questions, so a wrong "effect" was
  often the effect of an unrelated event. Now:
  - *APUSH and AP World* (`wrong_apush.py`, `wrong_world.py`): three wrong descriptions, three
    wrong causes and three wrong effects for each of the 155 and 148 developments (a changed
    detail, a reversed outcome or a common mix-up). When a question's choices are names, they
    come from the same period or unit and, above the easy tier, from close by in time.
  - *Psychology, Human Geography, U.S. Government, Biology, Statistics, English Language*
    (`wrong_concepts.py`): two wrong definitions for each of 590 terms. A definition question
    shows those two and the real definition of the closest related term.
  - Share of sentence-length wrong options that are another question's right answer, before →
    after: APUSH 0.71 → 0.05, World 0.70 → 0.08, Psychology 0.76 → 0.40, Human Geography
    0.72 → 0.41, U.S. Government 0.70 → 0.39, Biology 0.76 → 0.43, Statistics 0.39 → 0.27.
    `tools/tests/test_wrong_answers.py` keeps the tables complete, distinct from every real
    answer and balanced in length, and caps the share.
  - *Not changed:* chronology questions; choices that are names or terms; "which situation
    illustrates X" questions in the concept courses, whose wrong options are still situations
    written for other terms (this is most of the remaining 0.40); the related term's real
    definition as the third wrong choice.
  - Content versions: apush 1.3.0, apworld 1.2.0, appsych 1.1.0, aphug 1.2.0, apgov 1.1.0,
    apbio 1.2.0, apstats 1.1.0, aplang 1.0.0.

## Earlier: v3.3.1

- **Exam switcher in the Home title (3.3.1).** With more than one exam shipped, the Home title is
  a button (`home/exam_switcher.dart`): tapping it drops down the grouped exam list with the
  current exam ticked, and picking one switches at once and returns the path to the top. The
  exam name carries a caret to show it. Settings keeps its Exam row. Content is unchanged.

## Earlier: v3.3.0

- **Reading passages (3.3.0).** Fifteen new passages (`passages_new.py`, 75 questions): reported
  science and history with real names, dates and figures (Wald, Leavitt, Snow, Maguire's cab
  drivers, Goldgar on tulips, Anning, Wegener, Betty the crow, Nightingale, Vivian Maier,
  Tacoma Narrows), one argument with a concession, and four short narratives that stop
  without a moral. `passages.split_reading` now cuts each skill's passages into three bands by
  reading difficulty: a lesson takes 14 (ACT: 20) spread across its band and the rest of the
  band becomes that tier's practice bank. Before this, the densest 27 passages were never used
  on the SAT. Each SAT/PSAT reading skill goes from 42 to 84 questions.
- **Read by hand this round:** every dated event in the U.S. and world history tables (305
  rows) and every U.S. Government definition (123), all of which checked out; a sample of
  chemistry, physics, calculus and statistics items, which turned up one bad question (the
  solvent hexane offered as the thing most soluble in hexane; fixed). Seven older passages
  lost a flourish at the end where no question depended on it; the other 62 older passages
  keep their original, more polished voice.
- **Older passages rewritten.** The 32 short passages of the first set were rewritten in the
  same plainer, reported voice, with checked specifics added (the 1817 draisine, Svalbard and
  the 2015 Aleppo withdrawal, von Frisch, EPICA's 800,000 years, the Aswan dam and the Nile
  delta). Every detail a question relies on was kept, and nine options that cited removed
  sentences were rewritten. The 37 longer passages of sets 2 and 3 were read and left as they
  are apart from four endings: they are denser, already varied in form, and their evidence
  questions quote them word for word.
- **Read by hand, second round:** all Biology (129), Psychology (146) and Human Geography (142)
  definitions; two were tightened (lipid, secularism). A further sample of 32 numeric items
  turned up two bad premises (a wheel "spinning at 0 rad/s", a 300 m/s crosswind), both fixed.
- **More history passages.** AP World History: six new source passages, so every topic has one
  (15, up from 9). AP U.S. History: four more (20, up from 16), giving periods 1 and 9 a
  second passage and the Reconstruction and World War II topics a second as well.
- **Cues.** AP Physics: when every wrong answer would be longer than the round right one, the
  longest is usually traded for an equally tidy slipped-factor value (two of three flagged
  topics cleared; Newton's laws is still at 50%). The new passages' right answers are now the
  longest choice 19% of the time. In rhetorical synthesis one wrong
  sentence was lengthened in 13 of the 33 items, so the right one is the longest in 8 (was 21).
- Content versions: SAT/ACT 2.7.0, PSAT 1.1.0, AP Chemistry/Physics 1/U.S. History 1.2.0,
  AP Biology/World History/Human Geography 1.1.0.

## Earlier: v3.2.0

- **Question review (the 15 exams of 3.2.0).** Measured with `tools/audit/quality_report.py`
  (`--detail` per skill, `--tells` for cues) and guarded by `tools/tests/test_quality.py`.
  - *Tiers.* Concept courses (Psychology, Human Geography, U.S. Government, Biology, the two
    Statistics concept topics) now ask different kinds of question per tier: recall at easy,
    application at medium, close-concept discrimination and two-situation items at hard
    (`concept_gen.families`). Transitions are tiered by form with a new hard family of less
    common links (`trans_nuanced`); concision medium/hard are new "revise this sentence" items
    (`rw_concision`); chronology easy/medium differ by how close the rival date is.
  - *One right answer.* Concept tables declare `OVERLAPS`: pairs never offered against each
    other because a question on one could fairly be answered with the other. Several
    situations that fit two concepts were rewritten.
  - *Cues removed.* Numeric items: the right answer was rarely the largest choice (12% with
    four choices, 6% with five); `_extreme_distractors` now rebuilds a share of single-value
    items so both ends are near chance. Never-right catch-all choices in ACT Science were
    removed; "DELETE it" is right about a third of the time; collective/indefinite pronoun
    items now include plural cases; concision's right answer is no longer always shortest.
  - *Defects found in released content and fixed:* "$567/10" dollar amounts and garbled
    ratio wording (`rp_tax_tip`, `rp_ratio`), "a 8%"/"a 8-foot" (`util.a_an`), nonsense
    lead-in sentences on hard transition and modifier items, a percentile that rounded 52.5.
  - *Still open (reading fixed in 3.3.0):* AP Physics
    answers are more often the "round" number in three topics; `mod_opening_phrase` and
    rhetorical synthesis still favor one length. The audit's remaining failures are parser
    false positives on calculus notation (`apcalcab`, `apcalcbc`).

- **More exams (3.2.0).** The PSAT/NMSQT (`psat`: the SAT plan with its own seed and a
  smaller bank, scored on `psat_1520` = the SAT estimate less 40 per section) and six
  more AP courses: Statistics (`stats_gen`, the five-unit framework examined from May
  2027: 42 questions, four choices), World History (`world_gen`, apush-style tables of
  developments plus a passage per unit), and four concept-table courses built by
  `concept_gen.topic()`: U.S. Government, Psychology, Human Geography and Biology
  (Biology adds Punnett, Hardy-Weinberg, water-potential and energy-flow calculations).
  A concept table is one line per concept (`term | definition | situation | situation |
  group`); it yields four question families and the topic's teaching card. These
  courses are registered in `ap_exams2.py`; their hand-written cards are in
  `teaching_ap2.py`.

- **AP courses (3.1.0).** Six AP exams ship beside the SAT and ACT: Precalculus,
  Calculus AB, Calculus BC, Physics 1, Chemistry and U.S. History. Each is one domain
  whose `skills.yaml` sections are the course's units (`unit_headings: true` prints
  them on the home path) and whose skills are the topics taught within each unit, in
  teaching order (Precalculus 15 topics, Calculus AB 20, BC 26, Physics 1 17,
  Chemistry 19, U.S. History 16: Periods 2–8 are two topics each, each with its own
  source passage). Scored on `ap_5` (`ExamScoring.apScore`, a 1–5 estimate from
  multiple choice only; cut-offs 30/45/60/75%). The catalog is
  `tools/content_gen/ap_exams.py` (`Course` → `ExamPlan` + `exam.yaml`);
  `tools/scaffold_exams.py` writes `exam.yaml`/`skills.yaml` from it. Generators:
  `calc_gen`, `calc_bc`, `calc_topics` (the calculus skill table), `precalc_gen`,
  `precalc_topics`, `physics_gen`, `chem_gen`, `apush_gen` on the helpers in
  `ap_core.py`; teaching cards in `teaching_ap.py`. `registry.merge` *extends* a
  skill's family list, so an AP skill id must never reuse a SAT/ACT id (a test
  guards this). Practice-test layouts
  follow the May 2027 formats (Calculus 29 + 13, Precalculus 29 + 13, Physics 1 42 in
  85 min, Chemistry 60 in 90, U.S. History 55 in 55). **Not covered:** free response,
  graph-reading questions (there is no function-plot figure yet), and APUSH image/map
  sources. The sciences and history de-duplicate on the question stem
  (`ExamPlan.stem_signatures`) because many of their families draw from data tables.
- **SAT/ACT blueprint gaps filled (content 2.5.0).** SAT Math gained nonlinear
  equations, inference from data and lines/angles/triangles; ACT Math gained nonlinear
  equations, matrices and vectors, and trig functions (unit circle, laws of sines and
  cosines). New skills are `SkillSpec(isolated=True)`: they draw from their own RNG, so
  the existing bank regenerates byte-identical.
- **Eight exams.** Onboarding offers every exam listed in
  `assets/content/exams.json`; Settings → Exam switches (XP/streak/rewards carry
  across; each exam keeps its own lesson progress; mastery is per exam via
  `masteryKey`). Nothing in `lib/features/` hard-codes an exam: domains, the timed-test
  layout and the score scale come from the bundle (`Exam.timedTest`, `Exam.scoring`,
  `ExamScoring` — SAT 200–800/1600, ACT 1–36 + composite of English/Math/Reading).
- **Content (SAT/ACT 2.6.0, released AP courses 1.1.0, new exams 1.0.0):** SAT 126 lessons / 32,565 questions; ACT
  156 lessons / 23,370 questions (English, Math with 5 choices,
  Reading incl. 15 ACT-length passage sets, Science). Generated by `tools/generate_content.py` walking per-exam plans
  (`tools/content_gen/exam_plans.py`) over **question families** (`registry.py`):
  every skill has several distinct question forms per difficulty, round-robined within
  each lesson, and the validator fails any generated lesson with < 3 families or one
  family > 50% (`low_variety_lessons`). ACT English fill-ins are rewritten into the
  bracketed-portion / NO CHANGE format (`exam_plans.act_no_change`).
- **Generators:** math (`math_gen.py`, `math_extra.py`, ACT-only `math_act.py`),
  writing (`rw_gen.py`, `rw_extra.py`, ACT usage `rw_act.py`), reading passages
  (`passages*.py`, shared: 84 passages + 29 paired sets), science (`science_gen.py`: 40
  computed experiment scenarios + 21 authored viewpoint sets), teaching cards (`teaching*.py`).
- **Avatar & pets:** pack `mjcipriano/zany-test-prep-avatars` **v3.2.1** vendored by
  `tools/sync_avatars.py --full` (sprites downscaled to 384 px; `--local <checkout>`
  copies from disk). Pets level up while equipped (`PetEngine`) and evolve through
  Base → Shiny → Radiant stages (`RewardsService.evolvePet`); the store sells base
  stages only. `AvatarPreview` places head/face/ear items on each avatar's measured
  face (`face_fit_v1`: `FaceRig` + `ItemFit`, `faceFitRect`), draws hoods/headset
  behind the avatar, shrinks the scene when a tall hat would be clipped
  (`sceneScale`), and falls back to target boxes (headwear on `kHeadwearBrimLine`)
  for items without fit data; adds shadows/glow and an idle float. Tapping the
  avatar opens it full screen (`avatar_fullscreen.dart`). Store and customizer
  filter by category/rarity, search pets, and sort (`CatalogFilter`). Layout is
  guarded by `test/render/face_fit_test.dart` (every fitted item on every avatar),
  `test/render/catalog_geometry_test.dart` (whole catalog, fallback boxes) and the
  pixel tests in `test/render/overlap_test.dart`.
- **Quality:** `flutter analyze` clean; `dart format` clean; Flutter suite 539
  tests; Python tooling suite (`python -m unittest discover -s tools/tests -t .`) covers
  the registry, plans, orchestrator, validator, bundler and every generator family. CI
  runs all of it plus the validator for every exam and the bundle-freshness check.
- **3.0.0:** new look and a code cleanup; no content or save-format changes.
  - **Design system** (`lib/design/`): violet brand on a tinted page, white "ledge"
    cards and buttons (`LedgeBorder`), Fredoka display face (`assets/fonts`, OFL) for
    titles/labels/numbers, `HeroPanel`, `IconBadge`, code-drawn `ZanyMark`. All colour
    pairs still pass `test/unit/contrast_test.dart`.
  - **Home** (`features/home/`): split into `home_hero`, `home_cards`, `quick_actions`
    and `skill_path`. The path is one card per skill with a button per level (Easy /
    Medium / Hard) instead of one row per lesson; shortcuts are a four-across grid that
    falls back to wide tiles at large text sizes.
  - **Lessons:** answer choices are ledge tiles, the summary has a hero header;
    `lesson_player.dart` split into player, `teaching_view`, `lesson_bottom_bar`.
  - **Cleanup:** `app/feedback_effects.dart` is the only route to sound/haptics (the
    store, chest and avatar screens used to ignore the Sound switch);
    `domain/services/progress_stats.dart` holds the dashboard's aggregation (unit
    tested); `context.reduceMotion`; stricter lints (`analysis_options.yaml`, relaxed
    for tests in `test/analysis_options.yaml`); one test font loader
    (`test/helpers/fonts.dart`).
  - **CI:** the Screenshots workflow renders `test/screenshots/` and publishes the PNGs
    (artifact + `ci-screenshots` branch).
- **2.3.0:** seven upgrades, built on separate branches and integrated together.
  - **Answer-key audit** (`tools/audit/`): `automated_checks.py` re-solves math, checks
    structure/explanations on every question (fixed 339 items); `export_sample.py`
    (`--families`) + `compare.py` run blind independent solving of stratified samples.
    Two solver rounds fixed reversed SD keys, transition relations, possessive number,
    pronoun ambiguity, scatterplot fits, duplicate-value choices and more at the
    generator level (regression tests in `tools/tests/test_audit_phase3_fixes.py`).
    Final spot-checks: 99.4% / 99.3% agreement, 0 high-confidence disagreements.
  - **Adaptive SAT practice test** (`domain/services/timed_test.dart`,
    `features/test/test_result_views.dart`): module 2 of each section is harder or
    easier by module-1 accuracy (`timed_test.adaptive.route_threshold`, 0.6); original
    nonlinear, route-aware score curves (easier route caps at 640/section); ACT stays
    linear with its own curve.
  - **Smart practice + placement check:** `recommendation_engine`, `adaptive_difficulty`
    (~70% target, step up/down in session), `smart_practice`, `diagnostic_engine`;
    "Recommended for you" on Home; optional 12-question placement check at the end of
    onboarding (no XP; seeds `SkillMastery.seeded` estimates; retake from Home/Settings).
  - **Reminders** (`core/notifications/`, `reminder_planner`, `reminders_section`,
    `notification_route_handler`): opt-in local daily reminder + 8 PM streak nudge,
    permission asked only when enabled; offered on the onboarding goal step.
  - **Lesson resume** (`lessonResume.v1`, `lesson_resume_controller`): per-question,
    content-fingerprinted, no double XP; Resume / Start over; in-progress marker on Home.
  - **Long ACT passages** (`passages_long*.py`, `passage_panel.dart`): 12 single + 3
    paired 650–740-word sets, 9 questions each, dealt whole in the timed test.
  - **Accessibility:** screen-reader labels/announcements, text scaling to 2.0,
    WCAG-AA colours via `AppColors` + `design/contrast.dart`, 48dp targets, reduce
    motion; Progress/Achievements moved to the Home "More" menu; `test/a11y/`.
- **2.2.2:** avatar pack v3.2.1. Eight avatars whose art already wears glasses
  (`CatalogAsset.builtInSlots`, from the pack's `built_in_slots`) no longer get a second
  pair stacked on top: the equipped item stays equipped but is hidden on that avatar,
  and the customizer row says "<avatar> already wears glasses". Also reads the pack's
  hat data (`width_floor`, `clip_avatar_above` hat-hair clipping) for when hats return.
- **2.2.1:** hats retired from the store, customizer and chests (`kRetiredItemCategories`):
  the hat art is tilted and its underside shows over the face, which code can't fix.
  Art and catalog entries are kept; owned hats stay owned and return when the art is
  redrawn front-facing (plan in the pack's docs/hat_art_guidelines.md). Layout tests
  still load them (`includeRetired: true`).
- **2.2.0:** avatar pack v3.1.0 (`face_fit_v1`): masks, earrings/earbuds, hats and
  glasses fitted to each avatar's measured face (they used one box per slot and
  misaligned on most avatars); stray lines removed from 24 glasses sprites and 10
  avatars; earring pairs re-laid in proportion; 19 glasses renamed to match their art.
  Full-screen avatar view (tap the avatar). Store/customizer category chips (grouped
  "All" view), rarity chips, pet search, sort, Hide owned/Affordable/Equipped toggles.
  Home app bar no longer overflows on 360dp phones.
- **2.1.3:** content is versioned for real: `content_version` was stuck at 1.0.0;
  both exams are now 2.1.0, `build_bundle.py` fingerprints content into
  `content/exams/<exam>/content.lock.json` and fails (or `--bump`s) when content changes
  without a version bump; the app shows version + fingerprint; release notes list them.
- **2.1.2:** cheat code made reliable: counts on touch-down (a wobbling finger no
  longer turns taps into a scroll), bigger target, 1.5 s window, countdown, and also
  works on the Settings "Content version" row.
- **2.1.1:** avatar art vendored as WebP (APK 152 MB → ~75 MB; phones failed to
  parse truncated downloads); release CI verifies the APK (apksigner/zipalign/aapt2,
  size cap) and publishes a SHA-256; `ownership-proof.yml` for Android developer
  verification; docs/install.md covers install, troubleshooting and verification.
- **2.1.0:** 216 math families (+64), 35 new writing families, 18 new science scenarios
  + 8 viewpoint sets, 37 new reading passages + 13 paired sets; larger practice banks;
  releases cut by CI on version bump.
- **Bug fixes in 2.0.0** (from a full review of lib/): review sessions no longer
  dead-end when every answer is right; double-tap on Finish/See results/chest no longer
  applies twice; a timed-test section cannot be scored twice; review queue and Home badge
  are scoped to the active exam; corrupt profile + onboarded flag re-onboards instead of
  spinning; backup import for an unshipped exam stays consistent; day math is DST-safe;
  empty avatar catalog no longer crashes.

## Key commands

```bash
python tools/generate_content.py          # regenerate every exam (or --exam act)
python -m unittest discover -s tools/tests -t .   # tooling + generator tests
python tools/validate_content.py          # validate every exam (CI)
python tools/build_bundle.py --bump       # build bundles + exams.json; bump content_version if content changed
python tools/sync_avatars.py --full       # vendor the avatar pack (--tag vX.Y.Z)
flutter test                              # unit + widget + persistence + render tests
flutter test integration_test            # on-device end-to-end test
flutter build apk --release               # release APK -> build/app/outputs/flutter-apk/
```

## Architecture (quick map)

- `lib/app/` — `AppController` (Riverpod AsyncNotifier; bootstrap/lessons/review/profile/
  exam switch/rewards/pets/backup), `router.dart` (GoRouter), `app.dart`.
- `lib/domain/models/` — exam (timed test + scoring), skill/lesson/question/content_bundle,
  profile, progress (per-exam mastery keys, pet XP), avatar_catalog (evolution, variants, face rig + item fit),
  backup, reward.
- `lib/domain/services/` — answer_checker, leveling, streak, mastery, unlock, review,
  scoring, badges, game_service (applies a session: XP, streak, mastery, review, pets),
  rewards_service (chests, store, equip, pets/evolution), reward_engine, pet_engine,
  catalog_filter (store/customizer filtering and sorting).
- `lib/data/` — `KeyValueStore` (shared_preferences + memory), content/progress/avatar repos.
- `lib/features/` — onboarding (exam picker), home (hero, shortcuts, one skill-card path per domain), lessons,
  practice (balanced sampling), review, diagnostic, test (timed test per exam),
  progress (dashboard/skills), rewards (hub, chest, store with category/rarity filters, customizer + companions,
  full-screen avatar),
  settings (exam switch, backup, about).
- Canonical content in `content/exams/{sat,act}/`; runtime bundles in `assets/content/`.
- Docs: README + docs/ (architecture, content, content-authoring, gamification,
  persistence, release, roadmap, content-review). AI prompt docs in `content/prompts/`
  (SAT + ACT variants).

## Notes / decisions

- Content is generated by deterministic Python generators (fixed seed per exam) →
  reproducible and auditable; math/science answers are computed, writing is rule-based.
- Skill ids shared between exams reuse one generator; mastery is still scoped per exam
  (`sat` keeps bare keys for backward compatibility, other exams use `<exam>:<skill>`).
- Persistence is JSON in `shared_preferences` behind `KeyValueStore`; all `fromJson` are
  defensive (`safe_json.dart`) so updates never crash on old data.
- Widget tests inject the real bundles synchronously (`test/helpers/pump_app.dart`) and an
  in-memory store, so the suite is deterministic and headless.
- **Testing cheat:** tap **Content version** in Settings (or the "Content x.y.z" line on
  About) 10× quickly, at most 1.5 s apart; a countdown appears from the 5th tap and the
  10th grants +10,000 XP (`lib/features/settings/cheat_tap.dart` →
  `AppController.grantCheatXp`). Taps count on touch-down so a slight finger drag can't
  swallow them.
