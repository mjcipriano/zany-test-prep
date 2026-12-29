# Zany Test Prep

An **offline-first, Duolingo-style prep app for the SAT, the PSAT, the ACT and nineteen AP exams**, built in Flutter. Short
5–15 minute challenge lessons, gamified progression (XP, levels, streaks,
mastery, badges, crowns), full-length timed practice tests, and a spaced review
system — all working **completely offline after install**. No backend, no login,
no network.

- **Platform:** Android-first, architected cross-platform (iOS/web/desktop ready).
- **Exams:** pick the **SAT**, the **PSAT/NMSQT**, the **PSAT 8/9**, the **ACT** or
  one of nineteen **AP courses** (Precalculus, Calculus AB, Calculus BC, Statistics,
  Physics 1, Chemistry, Biology, Environmental Science, Computer Science Principles,
  U.S. History, World History, European History, U.S. Government, Macroeconomics,
  Microeconomics, Psychology, Human Geography, English Language, English Literature)
  at onboarding and
  switch any time by tapping the exam name in the Home title, or in Settings
  (XP, streaks and rewards carry across; each exam
  keeps its own path). AP practice is laid out by course
  unit and, within each unit, by the topics a class works through in order (Calculus
  AB Unit 1 is estimating limits, limit algebra, continuity, then limits at
  infinity), with a 1–5 estimate from the multiple-choice section.
- **Content:** every question is original and generated from a library of
  **question families** — many distinct forms per skill, mixed within each lesson
  so nothing feels like one template with new numbers.
  - SAT: 126 lessons, 33,389 questions
    (18,432 Math, a quarter of them typed answers, and 14,957 Reading & Writing).
  - ACT: 156 lessons, 24,840 questions
    (6,763 English, 15,713 Math, 678 Reading incl.
    22 ACT-length passage sets, 1,686 Science), with 4-choice Math and NO CHANGE-style English.
  - PSAT: 117 lessons, 7,316 questions, none of them in the SAT course, with the SAT's
    question types and test layout, a 320–1520 score estimate and the National Merit
    Selection Index.
  - PSAT 8/9: 108 lessons, 6,497 questions, none of them in the other two courses, the
    same layout and a 240–1440 estimate, pitched a step below the PSAT/NMSQT (its medium
    and hard tiers draw on easier forms, the densest reading passages are left out, and
    so are trigonometry and the other topics its framework does not list).
  - AP (topics / lessons / questions): Precalculus 15 / 45 / 1,965; Calculus AB
    20 / 60 / 2,153; Calculus BC 26 / 78 / 2,820 (all three with graphs to
    read); Statistics 17 / 51 / 1,777
    (the five-unit course examined from May 2027, with histograms, box plots,
    normal curves, scatterplots and residual plots to read); Physics 1
    17 / 51 / 1,967 (with motion graphs, free-body diagrams and lab data);
    Chemistry 19 / 57 / 2,102; Biology 12 / 36 / 1,403; U.S. History 16 / 48 / 1,374;
    World History 15 / 45 / 1,369; U.S. Government 10 / 30 / 1,286; Psychology
    13 / 39 / 1,631; Human Geography 11 / 33 / 1,401 (with maps to read: an invented
    country in Unit 1, real states and the organizations they belong to in
    Unit 4); English Language 11 / 33 / 684
    (23 nonfiction passages and 18 student drafts, fourteen and twelve of them of the exam's
    length, every question written by hand); Environmental Science 12 / 36 / 1,200 (with data tables, graphs and
    diagrams to read: food webs, matter cycles, soil and atmosphere layers);
    Macroeconomics 11 / 33 / 1,180 and Microeconomics 11 / 33 / 1,209 (with
    graphs to read: supply and demand, monopoly, production possibilities,
    AD–AS, the money market, loanable funds, foreign exchange); Computer Science
    Principles 14 / 42 / 1,358 (programs in the exam's pseudocode, robot-grid
    programs, reading sets and two-answer questions); European History
    10 / 30 / 1,035; English Literature 10 / 30 / 1,104 (29 poems and 32 passages
    of fiction and drama, from Shakespeare to Faulkner; 56 are in the public domain and
    five were written for the app; every question on them written by hand).
    Every topic of the official course descriptions that multiple choice can test has at least four
    questions (`content/coverage/`). Human Geography and both economics courses show five answer
    choices, as their exams do; all other exams show four.
    The three histories have more than a hundred source sets each (a document, a historian's passage, a
    picture, a map, a chart or a table with three questions), and a practice test is made of them.
    In every AP course the hard lessons teach how to plan a problem of several steps. Eight math and science courses, the SAT suite and ACT Math have
    questions of several steps that practice tests set aside as their hardest.
  - **Free response:** 100 tasks across all nineteen AP courses (document-based questions,
    essays, long and short problems, investigations), each with the exam's point structure
    as a checklist and a model answer. The student marks the work; the app does not grade
    writing.
  - **Reference sheets** for the exams that give one (SAT and PSAT Math, AP Statistics, Physics 1,
    Chemistry with a periodic table, Biology, Computer Science Principles, Environmental Science),
    compared with the official ones and open during lessons, tests and free response.
  - No copyrighted College Board or ACT, Inc. material.
- **Learning:** an optional placement check at onboarding, "Recommended for you"
  picks and Smart practice that adapts difficulty, per-question lesson resume, an
  adaptive SAT practice test (module 2 adapts to module 1), and opt-in reminders.
- **Every piece of content is reviewed, and the review is logged** (`content/reviews/`,
  summary in `docs/reviews.md`): how the answer was checked, whether each fact was read on a page, taken
  from a search summary or from memory, and which pages. A review lapses when its text changes, and CI
  fails if anything ships without one.
- **Answer keys are audited** (`tools/audit/`): for every exam, CI works out again the
  answer keys and the arithmetic in the explanations that it can read. Stratified samples
  were also solved blind.
- **Accessible:** screen-reader labels, large-text layouts, WCAG-AA colours, reduce motion.
- **Look:** a violet brand on a tinted page, chunky "ledge" cards and buttons, and the
  rounded Fredoka face for titles and numbers (light and dark themes).
- **Stack:** Flutter (stable, 3.35.5), Material 3, Riverpod, GoRouter,
  `shared_preferences` persistence.

> The data model is **exam-agnostic** (`exam_id`/`domain`/`section`/`skill`/…)
> and the UI reads domains, test layout and score scales from each exam's
> descriptor, so AP exams can be added with content alone.

## Screenshots

| Onboarding | Home / Path | Teaching card | Question |
| --- | --- | --- | --- |
| ![Onboarding](docs/screenshots/01_onboarding.png) | ![Home](docs/screenshots/02_home.png) | ![Teaching](docs/screenshots/03_teaching.png) | ![Question](docs/screenshots/04_question.png) |

| Instant feedback | Lesson complete | Achievements | Progress dashboard |
| --- | --- | --- | --- |
| ![Feedback](docs/screenshots/05_feedback.png) | ![Summary](docs/screenshots/06_summary.png) | ![Achievements](docs/screenshots/08_achievements.png) | ![Dashboard](docs/screenshots/09_dashboard.png) |

| Rewards hub | Chest reward | Store | Customize |
| --- | --- | --- | --- |
| ![Rewards](docs/screenshots/10_rewards.png) | ![Chest](docs/screenshots/13_chest_reward.png) | ![Store](docs/screenshots/11_store.png) | ![Items](docs/screenshots/14_avatar_items.png) |

### Avatar customization & pet companions

Meet the daily goal to earn chests, spend XP in the store, then dress up a
customizable avatar from the vendored art pack (110 avatars, 272 items including
64 Prism variants, 90 pet lines; hats are hidden for now until their art is
redrawn). Glasses, masks and earrings are fitted to each avatar's own face (every
avatar's eyes, nose and ears are measured), and the four side slots hold pets and
floating props. Tap the avatar to see it full screen. The store and customizer
filter by item type and rarity, and sort by price, rarity or name.
**Pets level up while equipped** and evolve from Base to Shiny to Radiant forms
(270 pet sprites in all); evolved stages are earned, never bought. Here's one
avatar built up layer by layer, plus a couple of other looks:

| Starter | + Earrings | + Glasses | + Scarf & badge |
| --- | --- | --- | --- |
| ![Starter](docs/screenshots/avatars/01_base.png) | ![Earrings](docs/screenshots/avatars/02_earrings.png) | ![Eyewear](docs/screenshots/avatars/03_eyewear.png) | ![Scarf & badge](docs/screenshots/avatars/04_badge_scarf.png) |

| Full look + pet | Another avatar | Two side slots |
| --- | --- | --- |
| ![Full look](docs/screenshots/avatars/05_full_look.png) | ![Luna](docs/screenshots/avatars/06_luna.png) | ![Sage](docs/screenshots/avatars/07_sage.png) |

> Screenshots are generated headlessly from the real app via
> `flutter test --tags screenshots` (see `test/screenshots/`). The **Screenshots**
> workflow (Actions tab) renders them in CI on any branch.

## Quick start

The whole toolchain is isolated to this repo. A [mamba](https://mamba.readthedocs.io/)
environment (`zany-test-prep`) provides JDK 17 + Python content tooling, and the
Flutter SDK + Android SDK are installed into a git-ignored `.tooling/` directory.

```bash
# 1. One-time setup: mamba env + Flutter 3.35.5 + Android SDK into .tooling/
bash scripts/setup_env.sh

# 2. Every shell: put flutter/dart/java/sdkmanager on PATH
source scripts/activate.sh

# 3. Sanity check the toolchain
flutter doctor

# 4. Run the app (device/emulator attached)
flutter run
```

If you already have a working Flutter + JDK 17 + Android SDK on your machine, you
can skip `setup_env.sh`/`activate.sh` and use your own toolchain.

## Common commands

```bash
# Validate the offline content banks (schema + referential + answer + variety checks)
python tools/validate_content.py

# Regenerate the canonical content JSON under content/exams/{sat,act}/
python tools/generate_content.py            # or --exam act

# Rebuild the app asset bundles (assets/content/*.bundle.json, *.bank.json, exams.json);
# --bump raises content_version for any exam whose content changed
python tools/build_bundle.py --bump

# Python tooling + generator tests
python tools/dev/run_tests.py

# Run unit + widget tests
flutter test

# Run the device tests on a connected phone or emulator
tools/dev/device_tests.sh

# Build a release APK
flutter build apk --release
# -> build/app/outputs/flutter-apk/app-release.apk

# Build a debug APK
flutter build apk --debug
# -> build/app/outputs/flutter-apk/app-debug.apk
```

> The content pipeline order is **generate → validate → bundle**. CI rebuilds the
> bundle and fails if the committed `assets/content/` is stale, so always run
> `python tools/build_bundle.py` and commit the result after changing content.

## Installing on a phone

Download the latest APK from
[Releases](https://github.com/mjcipriano/zany-test-prep/releases/latest), let the
download finish completely, then open it from **Files → Downloads**. See
[docs/install.md](docs/install.md) for step-by-step instructions, an ADB
alternative, troubleshooting (*"problem parsing the package"*), and the Android
developer verification plan.

## Building & shipping an APK

- **Local build:** `flutter build apk --release` produces
  `build/app/outputs/flutter-apk/app-release.apk`. By default this is
  **debug-signed**, which is fine for private/internal distribution.
- **CI artifacts:** GitHub Actions builds and uploads APKs automatically — see
  [docs/release.md](docs/release.md). Debug APKs are produced on every push to
  `master`; release APKs are produced on `v*` tags.
- **Private release:** tag a commit `vX.Y.Z` and push the tag. The Release
  workflow builds a release APK (and a best-effort `.aab`) and attaches it to a
  GitHub Release. Full steps in [docs/release.md](docs/release.md).

## Project structure

```text
.
├── lib/                     # Flutter app source
│   ├── main.dart            # entrypoint
│   ├── app/                 # AppController (Riverpod), GoRouter, root widget
│   ├── domain/
│   │   ├── models/          # exam-agnostic models (question, lesson, profile, progress…)
│   │   └── services/        # game engines (xp/level, streak, mastery, review, unlock, badges…)
│   ├── data/
│   │   ├── local/           # KeyValueStore interface + shared_preferences impl
│   │   └── repositories/    # content + progress repositories
│   ├── design/              # theme, colour/contrast tokens, ledge cards + buttons, brand mark
│   └── features/            # UI per feature (onboarding, home, lessons, review, …)
├── content/                 # canonical, exam-agnostic content (source of truth)
│   ├── exams/sat/           # exam.yaml, skills.yaml, lessons/, questions/, manifest.json
│   ├── exams/act/           # same layout: english / math / reading / science
│   ├── schemas/             # question.schema.json, lesson.schema.json
│   ├── prompts/             # reusable AI content-generation prompts
│   └── validators/          # validator docs
├── tools/                   # Python content pipeline
│   ├── generate_content.py  # regenerate every exam's bank (walks exam_plans.py)
│   ├── validate_content.py  # schema + referential + answer + variety checks (CI)
│   ├── build_bundle.py      # build assets/content/<exam>.bundle.json, .bank.json + exams.json
│   ├── content_gen/         # question families: math, writing, passages, science, teaching
│   └── tests/               # unittest suite for the tooling + every generator family
├── assets/content/          # built bundles the app loads at runtime (generated)
├── scripts/                 # setup_env.sh, activate.sh
├── .github/workflows/       # ci.yml, android-apk.yml, release.yml
└── docs/                    # this documentation set
```

## Documentation

| Doc | What's inside |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | App layers, Riverpod state, GoRouter navigation, content loading |
| [docs/content.md](docs/content.md) | Content schemas field-by-field, question types, the pipeline |
| [docs/persistence.md](docs/persistence.md) | Storage keys, JSON shapes, reset behavior, offline guarantees |
| [docs/gamification.md](docs/gamification.md) | XP, levels, streaks, daily goals, mastery, review, badges, crowns — with formulas |
| [docs/content-authoring.md](docs/content-authoring.md) | Question families, per-exam plans, adding a new exam (AP), the workflow |
| [docs/release.md](docs/release.md) | GitHub Actions workflows, cutting a private release, signing secrets |
| [docs/install.md](docs/install.md) | Installing the APK, troubleshooting, Android developer verification |
| [docs/roadmap.md](docs/roadmap.md) | Known limitations and the future roadmap |

## Privacy

The app stores all progress **locally on the device** (via
`shared_preferences`). It has no backend, requires no account, and makes no
network requests. Resetting progress from Settings wipes the local data.

## Content note

All practice content in this repository is **original, SAT- and ACT-style**
material, generated or authored for this project. It contains **no copyrighted
College Board or ACT, Inc. questions** or official test-prep material. "SAT" is a
trademark of the College Board and "ACT" is a trademark of ACT, Inc.; neither is
affiliated with nor endorses this app.
