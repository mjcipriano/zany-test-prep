# Architecture

Zany Test Prep is a single-package Flutter app with a clean, layered structure.
It is **offline-first**: all content ships as a bundled asset and all state is
persisted locally. There is no backend, no login, and no network dependency.

## Layers

The code under `lib/` is organized into four layers plus the feature UI:

```text
lib/
├── main.dart                # entrypoint: ProviderScope + ZanyApp
├── app/                     # composition root
│   ├── app.dart             # root MaterialApp.router + theme wiring
│   ├── app_controller.dart  # AppController (AsyncNotifier) + providers
│   └── router.dart          # GoRouter config + onboarding redirect
├── core/                    # cross-cutting services (e.g. SoundService)
├── domain/                  # pure business logic (no Flutter UI, no I/O)
│   ├── models/              # exam-agnostic data models
│   └── services/            # game engines (pure, deterministic, unit-tested)
├── data/                    # persistence + content I/O
│   ├── local/               # KeyValueStore interface + impls
│   └── repositories/        # ContentRepository, ProgressRepository
├── design/                  # theme + tokens, shared widgets, brand mark (see "Design system")
└── features/                # screen-level UI per feature
```

The dependency direction is **features → app → domain ← data**. `domain/models`
and `domain/services` have no dependency on Flutter widgets or on `data`, which
keeps the engines pure and testable.

### Design system (`lib/design/`)

- `theme.dart`: `AppTheme` (light/dark `ThemeData`, brand and domain colours, radii,
  the Fredoka display face for titles/labels/numbers with Roboto for body copy) and
  `AppColors`, the theme extension for readable accent variants (`textOn`, `fillFor`)
  and the brand `hero` panel colours. Every text/background pair is held to WCAG AA by
  `test/unit/contrast_test.dart`.
- `ledge_border.dart`: `LedgeBorder`, a rounded rectangle with a darker bottom band.
  It is what makes buttons, cards and answer choices look like chunky tiles; the
  button themes shrink the ledge while pressed and drop it when disabled.
- `widgets.dart`: `AppCard`, `HeroPanel`, `IconBadge`, `StatPill`, `ProgressBar`,
  `SectionLabel`, `CrownRow`; re-exports `brand.dart` (`ZanyMark`, drawn in code) and
  `motion.dart` (`context.reduceMotion`).
- Sound and haptics go through `app/feedback_effects.dart` (`feedbackProvider`), which
  checks the Sound and Haptics settings; screens never call the `SoundService` directly.

### `domain/models`

Exam-agnostic data classes, all with `fromJson` factories that parse the content
bundle and persisted JSON:

- `exam.dart`, `skill.dart` — exam descriptor and skill map.
- `lesson.dart` — a lesson (teaching card + ordered `question_ids`).
- `question.dart` — `Question`, `Choice`, `Stimulus`/`StimulusTable`,
  `ProducedAnswer`, and the `QuestionType` enum.
- `free_response.dart` — `FreeResponseTask` with its parts and rubric rows, and the sum
  of the rows a student ticks. `free_response_draft.dart` — a student's work in progress.
- `difficulty.dart` — `easy`/`medium`/`hard` with a numeric `weight` (1/2/3)
  used by the XP and mastery engines.
- `content_bundle.dart` — the in-memory `ContentBundle` (exam + skills + lessons
  + questions), with lookups by id.
- `profile.dart` — `UserProfile` (exam, daily goal, target date, theme, sound,
  haptics).
- `progress.dart` — `AppProgress` document: `GameState`, per-lesson
  `LessonProgress`, per-question `QuestionStat`, per-skill `SkillMastery`, and
  the `ReviewItem` queue. Also defines `dayKey()` for day-granular dates.

### `domain/services` (the engines)

Pure, deterministic logic with real unit tests. Each engine is a `const` class
operating on plain inputs so it can be tested in isolation:

| Engine | File | Responsibility |
| --- | --- | --- |
| `XpEngine` + `LevelEngine` | `leveling.dart` | XP per answer/lesson; XP→level mapping |
| `StreakEngine` | `streak_engine.dart` | Day-based streak extend/reset logic |
| `MasteryEngine` | `mastery_engine.dart` | 0–100 per-skill mastery updates |
| `ReviewEngine` | `review_engine.dart` | Missed-question review queue + priorities |
| `UnlockEngine` | `unlock_engine.dart` | Which lessons are unlocked / suggest next |
| `Badges` | `badges.dart` | Achievement predicates + granting |
| `AnswerChecker` | `answer_checker.dart` | Grading MC and student-produced answers |
| `GameService` | `game_service.dart` | Orchestrates all of the above for a lesson |

`GameService.applyLessonResult(...)` is the heart of the app: given a finished
lesson attempt, it updates XP, level, streak, daily goal, per-lesson progress,
per-question stats, mastery, the review queue, and badges in one pass, then
returns a `LessonOutcome` for the UI to celebrate. See
[gamification.md](gamification.md) for the formulas.

### `data`

- `local/key_value_store.dart` — a tiny `KeyValueStore` interface with two
  implementations: `PrefsStore` (backed by `shared_preferences`) and
  `MemoryStore` (used in tests). Keeping persistence behind an interface makes
  the app trivial to test without a real device.
- `repositories/content_repository.dart` — loads and caches the offline content
  bundle from `assets/content/<exam>.bundle.json`, adds the practice bank from
  `<exam>.bank.json` when asked (and reads the enabled-exam list
  from `assets/content/exams.json`). The asset reader is injectable so tests can
  supply content directly.
- `repositories/progress_repository.dart` — serializes `UserProfile` and
  `AppProgress` to JSON in the key/value store. See
  [persistence.md](persistence.md).

### `design`

`theme.dart` defines the Material 3 light/dark themes; `widgets.dart` holds
shared UI building blocks used across features.

### `features`

Screen-level UI, one folder per feature: `onboarding`, `home`, `lessons`,
`review`, `progress` (skills), `achievements`, `free_response`, and `settings`. Each screen reads
the current `AppData` from the `appControllerProvider` and calls controller
methods to mutate state.

#### Free response (`lib/features/free_response/`)

The one feature the app does not grade. `FreeResponseScreen` has two pages: the work
page (directions, sources, a text field per part, an optional clock) and the scoring
guide (the student's words, a checkbox per rubric row, a model answer that opens on tap,
a running total). `TaskSources` lists a long set of documents by title and reuses
`StimulusView`, the widget questions use; the toolbar's **Sources** button opens the same
list in a sheet. `PracticeClock` reads the wall clock (`wallClockProvider`), so it is
right after the phone has slept beside a student writing on paper. Drafts live in
`freeResponseDraftsProvider`; saving a score goes through
`AppController.saveFreeResponseScore`, which pays a fixed 20 XP once a day per task
(fixed, because the student sets the score) through `GameService.applyFreeResponse`. The
Home card appears only when `ContentBundle.freeResponse` is not empty.

#### Reference sheets (`lib/features/reference/`)

`ReferenceButton` opens the active exam's sheet over a lesson question, a practice test or a
free-response task; it shows nothing when the exam gives none, or not in that part (the SAT has
its sheet in Math only). The bottom sheet covers nine tenths of the screen, so the clock of a
practice test stays in view and keeps running; when the time is up the test closes it.
`/reference` shows the same `ReferenceSheetView` as a page, from Home. `FormulaText` lays out the
sheet markup itself (`formula_layout.dart`): real fractions and roots, line breaks before signs,
and the words for a screen reader from `domain/models/formula.dart`. `ReferenceRepository` reads
`content/reference/`; see [content.md](content.md).

## State management — Riverpod

State flows through a single root controller plus a few small providers, defined
in `lib/app/app_controller.dart`.

### `AppData` (immutable snapshot)

`AppData` is the immutable session handed to the UI:

```dart
class AppData {
  final ContentBundle bundle;   // loaded offline content
  final UserProfile? profile;   // null until onboarding completes
  final AppProgress progress;   // XP/streak/mastery/review/etc.
  final bool onboarded;
  final int revision;           // bumped to force UI rebuilds on mutation
}
```

`AppProgress` is a mutable document; the `revision` counter is what changes the
identity of the snapshot so Riverpod-driven widgets rebuild after an in-place
mutation. `AppData.bump(...)` returns a new snapshot with `revision + 1`.

### `AppController` (`AsyncNotifier<AppData>`)

`AppController.build()` is async: it awaits the `KeyValueStore`, constructs the
`ProgressRepository`, loads the persisted profile/progress, and loads the content
bundle for the profile's exam (defaulting to `sat`). Mutating methods persist
first, then publish a new `AsyncData` snapshot:

- `completeOnboarding(...)` — creates the local profile, marks onboarded.
- `completeLesson(lesson, results)` — delegates to `GameService`, persists
  progress, and returns a `LessonOutcome`.
- `updateProfile`, `setDailyGoal`, `setThemeMode`, `setSound`, `setHaptics`,
  `setTargetDate` — settings mutations.
- `resetProgress()` — wipes all local data and returns to a fresh, un-onboarded
  state.

### Providers

| Provider | Purpose | Overridable in tests |
| --- | --- | --- |
| `appControllerProvider` | the root `AsyncNotifierProvider<AppController, AppData>` | yes |
| `contentRepositoryProvider` | the `ContentRepository` | yes (inject a fake asset reader) |
| `keyValueStoreProvider` | builds the `PrefsStore` | yes (override with `MemoryStore`) |
| `gameServiceProvider` | the `GameService` | yes |

Because the store and content repository are providers, widget and integration
tests can inject a `MemoryStore` and in-memory content without touching disk or
assets.

## Navigation — GoRouter

`lib/app/router.dart` exposes `routerProvider`, a `GoRouter` wired to the
controller:

- It listens to `appControllerProvider` and refreshes the router whenever app
  state changes (via a `ValueNotifier` `refreshListenable`).
- A `redirect` enforces onboarding: while content is loading or errored it does
  nothing; otherwise an un-onboarded user is sent to `/onboarding`, and an
  onboarded user visiting `/onboarding` is sent to `/home`.

Routes:

| Path | Screen |
| --- | --- |
| `/onboarding` | onboarding flow |
| `/home` | home / learning path (initial location) |
| `/lesson/:id` | lesson player (`?review=true` for review mode) |
| `/review` | review queue session |
| `/free-response` | the exam's free-response tasks, grouped by kind |
| `/free-response/:id` | one task: work, then the scoring guide |
| `/reference` | the exam's reference sheet |
| `/skills` | per-skill mastery / progress |
| `/achievements` | badges |
| `/settings` | settings |
| `/about` | about page |

## Content loading

At startup the `AppController` asks the `ContentRepository` for the bundle of the
active exam. The repository reads `assets/content/<exam>.bundle.json` (built from
the canonical content by `tools/build_bundle.py`), parses it into a
`ContentBundle`, and caches it. The bundle contains the exam descriptor, skill
map, all lessons and their questions, and the free-response tasks: all that Home and
the lessons need. See [content.md](content.md) for the bundle shape and the
generate → validate → bundle pipeline.

The other questions, the practice bank, are in `<exam>.bank.json`. The SAT's is 36 MB of
40, so nobody waits for it at the start:

- `AppData.bundle` is always the first file's. Home watches
  `allQuestionsProvider(examId)` (`lib/app/all_questions.dart`), which loads the bank
  behind it. When Home shows another exam nothing holds on to the old bank, and its
  memory is freed.
- A screen that draws from all questions (practice test, Smart, Quick and Challenge
  practice, Survival, the placement check) wraps itself in `AllQuestions`
  (`lib/features/practice/all_questions.dart`): a waiting page, a "Try again" page, then
  the screen with a complete `ContentBundle`. Review and the progress page do so only if
  one of the student's own questions is in the bank.
- `ContentBundle.questions` asserts that the bundle is complete, so a screen that forgets
  to wait fails in a test. Before that, `mayHave(id)` tells an exam's questions by the
  prefix of their ids, so the count of due reviews is right from the start.

Dart runs on the app's main thread, so `loadJsonAsset`
(`lib/data/repositories/json_asset.dart`) reads the bytes and builds the models in a
background isolate. An exam switch covers the app with a "Loading" card
(`examLoadingProvider`) until the first file is in. Whatever goes into a `ContentBundle`
must therefore be plain data that can be sent between isolates.
`tools/dev/bench_startup.dart` and `integration_test/startup_test.dart` compare the times
with loading everything first, on the UI isolate, as the app did up to v3.19.0.

## Testing seams

The architecture is built for testability:

- Engines are pure `const` classes — straightforward unit tests with no mocks.
- `KeyValueStore` has a `MemoryStore` implementation for persistence tests.
- `ContentRepository` accepts an injectable `AssetReader`. With one, it parses on the
  calling isolate: a widget test runs on a fake clock and cannot wait for another one.
  The isolate path is covered by `test/unit/content_repository_test.dart`.
- All key dependencies are Riverpod providers, overridable per test.

Run them with `flutter test` (unit + widget) and `tools/dev/device_tests.sh` (every file
in `integration_test/`, on a connected device or emulator; the "Device smoke test"
workflow runs it). The steps of the device tests are in `test/helpers/device_flows.dart`
and also run headlessly, in `test/widget/device_flows_test.dart`.

## Exam-agnostic UI

Nothing in `lib/features/` hard-codes an exam. Screens read the active
`ContentBundle`:

- **Domains** come from the bundle's skill map (`bundle.domainIds`,
  `domainName`, `domainIndex`), so the home path shows one track per domain
  (SAT: Reading & Writing, Math; ACT: English, Math, Reading, Science) coloured
  from `AppTheme.domainPalette`. Practice sampling (`balancedSample`,
  `interleaveByDomain`) and the dashboard group by those domains.
- **Timed test** layout (`Exam.timedTest`, from `exam.yaml`) and **scoring**
  (`Exam.scoring` → `ExamScoring`: SAT 200–800 / 1600, ACT 1–36 / composite of
  English+Math+Reading) are data, not code.
- **Exam switching**: `AppController.switchExam` loads another bundle and updates
  the profile; `AppData.exams` (from `assets/content/exams.json`) feeds the
  onboarding picker and the Settings switcher.
