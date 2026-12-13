# Known limitations & roadmap

## Known limitations

- **AP is multiple choice only.** The six AP courses cover each course's units with
  original multiple-choice questions and estimate a 1–5 score from them. Free-response
  questions (about half of each exam, more for U.S. History) are not offered, because
  the app cannot grade written work. There is no function-plot figure yet, so the
  graph-reading questions common on the Calculus, Precalculus and Physics exams are
  replaced by tables and descriptions. AP U.S. History questions are mostly direct
  questions on causes, effects and chronology with one short secondary-source set per
  topic; the real exam ties every question to a source, including images and maps.
- **Eight exams.** The SAT, the ACT and six AP courses ship; switching exams in Settings keeps XP, streaks and
  rewards (lesson/question ids are exam-prefixed, so each exam keeps its own path
  progress; skills with the same id share mastery across exams).
- **Score estimates are approximate.** Section scores come from original nonlinear,
  route-aware curves, not an official equating table.
- **ACT Reading** has 15 ACT-length passage sets (9 questions each) plus the shared
  short-passage pool.
- **Resume** is per-question for lessons; reviews and practice sessions are not resumable.
- **Audio is a small SFX set.** The app ships original melodic cues + Kenney CC0
  clicks (`assets/audio/`, gated by the Sound setting); there is no music or
  voiceover yet.
- **Single-file persistence.** State is JSON in `shared_preferences`. This is robust at
  the current scale (hundreds of entries) but is not a query-able database.
- **Content breadth.** SAT: 126 curated lessons + practice bank (33,680 questions);
  ACT: 156 lessons + bank (23,400 questions). The AP courses are smaller (1,056 to 2,496
  questions each, 15 to 26 topics): AP Physics 1, Chemistry and U.S. History mix generators with
  hand-written pools, so their practice banks hold fewer questions per skill. Every generated skill mixes several
  question families per difficulty. Passage-based reading comprehension is authored
  (69 passages + 29 paired sets, shared by both exams), so heavy passage-reading-only
  practice still cycles sooner than math, grammar or science; ACT Reading has 495 items.
- **Android-first.** iOS/web/desktop targets are scaffolded and the code is
  cross-platform, but only Android is built/tested in CI.

## Roadmap

**Content**
- Grow the bank (more lessons per skill, more reading passages, more grid-ins).
- Add AP (Biology, Chemistry, Calculus, Statistics) exams using the existing
  per-exam plans.

**Learning**

**Platform & polish**
- iOS, web, and desktop builds in CI; release signing for Play Store.
- Richer animations/sound; iOS notification wiring.

**Infrastructure**
- Migrate persistence to Drift/Isar if the data model grows query-heavy.
- Content authoring tooling/CLI and a near-duplicate similarity check beyond exact
  normalization.
