# Known limitations & roadmap

## Known limitations

A fuller, exam-by-exam evaluation against the official specifications (December 2026,
version 3.8.0) is in `docs/gap-report.md`, with one report per exam in `docs/gaps/`. It
lists errors to fix first, gaps that run across exams, and a suggested order of work.

- **Free response is marked by the student.** Since v3.19.0 every AP course has three to
  eight free-response tasks (100 in all) with a scoring guide and a model answer. The app
  cannot grade writing: the student ticks the rows of the guide, a row is all or nothing,
  and the 1–5 estimate still comes from multiple choice alone. The courses hold about one
  full free-response section each, two for the histories' essays. The rubric rows follow the
  official point structure in the app's own words; no teacher has read them. For AP Environmental
  Science the reference sheet shown in Bluebook could not be read: ours follows the directions
  printed in the 2025 exam and says so.
- **AP multiple choice.** Calculus AB, Calculus BC and Precalculus have
  graph-reading questions (13 to 17% of each course); a question shows one graph and
  four written choices, never four graphs to choose among. They include the chain rule
  from two graphs, semi-log plots and tangent graphs. Physics 1 has motion,
  force, energy and momentum graphs, free-body and torque diagrams, fluid diagrams and
  best-fit lines through lab data in 15 of its 17 topics, about one question in four
  there. Statistics has histograms, dot plots, box plots, normal curves, the graph of a
  probability distribution, dot plots of simulated results, scatterplots, lines of best
  fit and residual plots in six of its sixteen topics, about one question in ten over the
  course; two-way tables are shown as text tables, and its inference topics have no
  graphs. Chemistry and Biology still describe in words what the exams show as a graph or
  a diagram. Each history course has 54 sets of three questions on a source since v3.20.0
  (documents, historians' passages, pictures, maps, charts, tables), and a practice test takes 54
  of its 55 questions from them, as the exam does, so three tests use them up. The questions in
  lessons are still mostly direct ones on causes, effects and chronology. U.S. Government,
  Psychology, Human Geography and most of Biology ask you to define concepts and
  recognize them in situations. Since v3.17.0 each also has 147 to 213 questions on a
  table, graph or diagram, and so has Chemistry; they stand alone, where the real exams
  often ask several on one study, and all their data are invented. Text sources, photographs
  and cartoons are still missing (Human Geography has maps in its first unit only,
  described below). These four are also among the smallest courses, so questions on a topic repeat the same
  concepts from different angles. In these courses a "which situation illustrates X"
  question still takes its wrong options from situations written for other terms.
- **Reasoning questions are a start.** Physics 1, both economics courses and Computer
  Science Principles have 93 to 204 each since v3.18.0. Most of each bank is still
  calculation or term matching.
- **Questions of several steps are few.** 1,184 since v3.19.0: SAT 192, PSAT 138,
  PSAT 8/9 80, ACT Math 246, Calculus AB 71, BC 81, Precalculus 70, Statistics 74,
  Chemistry 64, Biology 58, Physics 1 60, Environmental Science 50. Practice tests set 4 to
  8 places aside for them. Since v3.20.0 the hard lessons of every AP course teach how to plan
  such a problem (`hard_lessons_*.py`), and since v3.21.0 so do all hard math lessons of the SAT and the PSATs
  (`teaching_suite.py`) and 7 of the 30 in ACT Math. Reading, writing, English and science lessons, and the other 23 in
  ACT Math, are still the same at every tier. The rest of each hard tier is unchanged, and Psychology, Government, Human Geography, the
  histories, both English courses and economics have none.
- **AP English Language is still one of the smaller courses.** Since v3.20.0 it has 21 reading
  passages, 12 of them of the exam's length (603 to 827 words, ten in the public domain and two
  written for the app), 15 student drafts and 636 questions; a practice test uses only texts of
  the exam's length, and drafts repeat after three tests. 216 questions are a term warm-up that
  the exam does not ask. The published figures quoted in the drafts were confirmed only through
  search results (`docs/fact-checks/v320-lang.md`).
- **AP English Literature has no published text after 1930.** Sixty-one texts, 29 poems and
  32 passages of fiction or drama, from Shakespeare, Bradstreet and Swift to Hughes, Eliot,
  Woolf, Hurston, Toomer, Hemingway and Faulkner, give 732 reading questions; another 288
  are on terms. Fifty-six were first published in 1930 or earlier, the present limit of the
  public domain in the United States (the limit moves a year each January;
  `docs/aplit-1931.md` lists what to take next). The real exam draws more on later writing,
  which is in copyright and is not reprinted here; three poems and two stories written for
  the app, and labeled so, stand in for it. A practice test deals five texts of eleven
  questions, at least two poems and two prose passages. The lessons use the first eighteen
  texts; the other forty-three appear in practice tests and the practice bank, because a
  lesson holds at most 25 questions.
- **What the newer AP courses draw, and what they do not.** Macroeconomics and
  Microeconomics include graphs to read: supply and demand with shifts, price controls and
  a tax, a competitive firm's cost curves, monopoly, monopolistic competition, a labor
  market with one employer, externalities, Lorenz curves, production possibilities, AD-AS,
  the money market, the market for reserves, loanable funds, the Phillips curve and
  foreign exchange, and in Microeconomics the long-run average total cost curve and 2×2
  payoff matrices (shown as tables, with made-up payoffs). Bank balance sheets are not
  drawn. Environmental Science includes data tables and line graphs, and diagrams in six
  of its topics (food webs, an energy pyramid, the water, carbon and nitrogen cycles, a
  soil profile, the layers of the atmosphere, survivorship curves, the demographic
  transition, a temperature inversion, biomagnification), about one question in six
  together; it has no maps. Human Geography has maps in Unit 1 only, about one question in
  three there: a choropleth map, a dot distribution map, graduated circles, isolines and
  a map with a scale bar, and a cartogram, all of an invented country. Unit 4 has maps of
  real states (Europe, Southeast Asia, Africa, from Natural Earth's public-domain outlines)
  with the members of the European Union, NATO, ASEAN and the African Union shaded, as
  each organization listed them in December 2026; Malta, Singapore and five island states
  of Africa are too small to show at that scale, and the questions do not turn on them.
  A change of membership means editing two lists (`map_figures.py` and
  `tools/audit/map_figures.py`). The Arctic Council has a map seen from above the pole.
  Maps of the past: the states of 1861, the growth of the European Union,
  and since v3.20.0 eight more (`history_maps.py`): Europe about 1550 and in 1648, 1815, 1914 and
  1955, Eurasia about 1700, the Mongol khanates about 1300 and Africa in 1914, drawn from the
  Cliopatria dataset (CC BY 4.0, credited in the app) with its faults corrected against a second
  source. The outlines of the Holy Roman Empire and the German Confederation are on none of them,
  and US maps whose lines do not follow state borders are not drawn. The United Nations is not mapped (nearly every
  state is a member).
  World regions, migration routes and hearths are not mapped either. AP CSP has robot-grid programs (the grid
  is drawn in text characters), a reading set and two-answer questions; a two-answer
  question is answered by choosing the right pair of statements from four pairs, because
  a question in the app takes one choice. European History has one source passage per
  topic, as World History does.
- **Checked against sources:** every course, with the limits in `docs/fact-checks.md` and
  `docs/release-readiness.md` line 3. For v3.20.0 the exam formats, scopes and reference sheets
  were read on College Board's and ACT's own pages (`docs/fact-checks/v320-*.md`).
- **Topics.** Since v3.21.0 every official topic that multiple choice can test has at least four questions
  (`content/coverage/`, checked in CI). Four is few: `review_log.py coverage --exam X --all` shows where more would help most.
- **Some grammar answers can still be guessed.** From the form of the four options alone a trained guesser gets up to .72 in some computed
  grammar types and .82 in a few punctuation types (chance is .25); most of the others are near .5, because only two marks or verb forms
  are possible. `tools/tests/test_rw_tells.py` holds the caps. In math, 54 SAT types still favor one rank of the right number.
- **Date-order questions** are still a large part of the history courses: 432 of 1,369 in World History, 264 of 1,035 in European History.
- **Facts known only from a search.** `docs/reviews.md` counts the pieces with a claim that rests on a search summary, because the
  page could not be opened; `review_log.py todo --exam X --basis search` lists them. Most pages read are Wikipedia articles.
- **Reading passages of the SAT suite are often longer than the real ones.** The official limit is 150 words; since v3.21.0 the pairs keep
  to it, but many of the older single passages have up to 190.
- **The PSAT 8/9 is pitched lower by construction, not by calibration.** Its medium and
  hard tiers draw partly on the tier below, and the densest third of the reading
  passages is left out. It has not been compared with difficulty data from the real
  test, which the College Board does not publish.
- **Checked on an emulator, not on a phone.** The "Device smoke test" workflow runs a student's
  whole path on an Android emulator (first lesson, free response with a restart, an AP World
  practice test, a reminder, every kind of figure) and times the start. No one has used this
  version on a physical device: `docs/phone-check.md`.
- **Reading passages are still the thinnest content.** Each SAT/PSAT reading skill has 84
  passages (14 per lesson, 14 more per tier in the bank). The first 32 were rewritten in
  3.3.0; the 37 longer ones of sets 2 and 3 keep their original wording because their
  evidence questions quote them.
- **Some answer cues remain** (see PROGRESS.md): AP Physics answers are more often the
  round number in three topics, and two English forms still favor one choice length.
- **The PSATs share question types with the SAT, not questions.** Since v3.20.0 no question is on
  two of the three tests, and each leaves out what its framework leaves out. The split costs the
  SAT some depth: its thinnest reading skill now lasts 11 practice tests without a repeat. The
  official pages disagree on margin of error in the PSAT; a few questions stay.
- **Twenty-three exams.** The SAT, two PSATs, the ACT and nineteen AP courses ship; switching exams (from the Home title or in Settings) keeps XP, streaks and
  rewards (lesson/question ids are exam-prefixed, so each exam keeps its own path
  progress; skills with the same id share mastery across exams).
- **Score estimates are approximate.** Section scores come from original nonlinear,
  route-aware curves, not an official equating table.
- **ACT Reading** has 15 ACT-length passage sets (9 questions each) plus the shared
  short-passage pool.
- **Resume** is per-question for lessons, and free-response work is kept; reviews, practice
  sessions and practice tests are not resumable (leaving a practice test asks first).
- **Audio is a small SFX set.** The app ships original melodic cues + Kenney CC0
  clicks (`assets/audio/`, gated by the Sound setting); there is no music or
  voiceover yet.
- **Single-file persistence.** State is JSON in `shared_preferences`. This is robust at
  the current scale (hundreds of entries) but is not a query-able database.
- **Content breadth.** SAT: 126 curated lessons + practice bank (33,389 questions);
  ACT: 156 lessons + bank (24,328 questions). The AP courses are smaller (636 to 2,577
  questions each, 15 to 26 topics): AP Physics 1, Chemistry and U.S. History mix generators with
  hand-written pools, so their practice banks hold fewer questions per skill. Every generated skill mixes several
  question families per difficulty. Passage-based reading comprehension is authored
  (84 passages + 29 paired sets, shared by both exams), so heavy passage-reading-only
  practice still cycles sooner than math, grammar or science; ACT Reading has 615 items.
- **Android-first.** iOS/web/desktop targets are scaffolded and the code is
  cross-platform, but only Android is built/tested in CI.

## Roadmap

**Content**
- Grow the bank (more lessons per skill, more reading passages, more grid-ins).
- Group the AP data questions into sets of several on one study; pictures and text sources for
  Government and Human Geography (the picture stimulus and its tools exist since v3.20.0).
- Hard-tier lessons for the SAT, PSAT and ACT.
- More questions for the topics with only four to six; the single reading passages cut to 150 words.
- AP Literature: the works of 1931 from 1 January 2027 (`docs/aplit-1931.md`).

**Learning**

**Platform & polish**
- iOS, web, and desktop builds in CI; release signing for Play Store.
- Richer animations/sound; iOS notification wiring.

**Infrastructure**
- Migrate persistence to Drift/Isar if the data model grows query-heavy.
- Content authoring tooling/CLI and a near-duplicate similarity check beyond exact
  normalization.
