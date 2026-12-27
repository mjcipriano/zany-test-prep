# Persistence model

The app is **offline-first**: all state lives on the device and survives force-close
and restart. There is no backend, account, or network call.

## Where it lives

State is JSON-serialized and stored via `shared_preferences`, behind a small
`KeyValueStore` interface (`lib/data/local/key_value_store.dart`) so it can be faked
in tests (`MemoryStore`). The repository is `ProgressRepository`
(`lib/data/repositories/progress_repository.dart`).

Keys:

| Key            | Contents                                  |
|----------------|-------------------------------------------|
| `profile.v1`   | `UserProfile` (exam, daily goal, target date, sound/haptics/theme, createdAt) |
| `progress.v1`  | `AppProgress` (see below)                  |
| `onboarded.v1` | `"true"` once onboarding is complete       |
| `lessonResume.v1` | In-progress lessons (`LessonResumeBook`, see below) |
| `freeResponseDrafts.v1` | Free-response writing and marks (`FreeResponseDrafts`, see below) |

## `AppProgress` shape

```jsonc
{
  "game": {
    "totalXp": 130, "currentStreak": 4, "longestStreak": 7,
    "lastActiveDay": "2026-06-14", "dailyXp": 40, "dailyDay": "2026-06-14",
    "earnedBadges": ["first_lesson", "streak_3"]
  },
  "lessons":       { "<lessonId>": { "completed": true, "bestCorrect": 18, "total": 20, "stars": 3, "timesCompleted": 2, "lastCompletedDay": "..." } },
  "questionStats": { "<questionId>": { "attempts": 3, "correct": 2, "lastCorrect": true, "totalResponseMs": 12000 } },
  "skillMastery":  { "<skillId>": { "mastery": 62.0 } },
  "reviewQueue":   [ { "questionId": "...", "skillId": "...", "priority": 4, "lastReviewedDay": "..." } ],
  "freeResponse":  { "<exam>/<taskId>": { "best": 5, "last": 4, "total": 7, "lastDay": "2026-12-22", "xpDay": "2026-12-22" } }
}
```

Day-granular values (streak, daily goal, review) are stored as `yyyy-MM-dd` strings
to avoid timezone/precision bugs.

## In-progress lessons (`lessonResume.v1`)

Leaving a lesson part-way (back button, app killed, phone restarted) keeps the
attempt: `lib/domain/models/lesson_resume.dart`, held by `lessonResumeProvider`
(`lib/app/lesson_resume_controller.dart`).

```jsonc
{ "schema": 1, "lessons": [ {
  "exam": "sat", "lesson": "<lessonId>", "fp": "1a2b3c4d", "total": 14,
  "teachingDone": true, "index": 6,
  "answers": [ { "id": "<questionId>", "correct": true, "ms": 8400, "choice": "B" },
               { "id": "<questionId>", "correct": false, "ms": 5100, "text": "3/4" } ],
  "startedAt": "2026-10-25T09:30:00.000", "updatedAt": "2026-10-25T09:41:12.000" } ] }
```

- Keyed by exam + lesson id; at most 20 entries (oldest dropped). Written after
  the quiz starts, every Check, and every Continue — a few hundred bytes, kept
  apart from `progress.v1` so per-answer saves stay cheap.
- `answers` has `index` entries, or `index + 1` when the student left on the
  feedback view (resume re-shows that feedback).
- `fp` is an FNV-1a hash of the lesson's question ids/order, prompts, choices,
  and answer keys. If the shipped content no longer matches, the save is
  discarded on open (and the home marker hidden) instead of resumed.
- No XP is granted mid-lesson. `completeLesson` clears the save *before*
  granting XP, so a crash can lose an attempt but never pay it out twice.
- Reset and backup import remove the key; backups do not include it.
- Reviews and practice sessions are not saved.

## Free response: scores and drafts

Scores are in `progress.v1` under `freeResponse` (above): the best and the last score the
student gave themselves, out of `total`. If a content update changes what a task is worth,
the best starts over. `xpDay` is the last day the task paid XP (once a day). A save from
before the field existed loads with none.

Drafts are in `freeResponseDrafts.v1`, held by `freeResponseDraftsProvider`
(`lib/app/free_response_controller.dart`):

```jsonc
{ "schema": 1, "drafts": [ {
  "exam": "apush", "task": "dbq-railroads",
  "responses": { "A": "The student's text" },   // by part label
  "seconds": 1312, "scoring": true,              // clock; scoring guide opened
  "runningAt": 1798387200000,                    // only if the clock was running: when stored
  "guide": "1a2b3c4d", "marks": ["A.0", "A.2"],  // ticked rows, "<label>.<row>"
  "saved": false } ] }                           // these marks are already a saved score
```

- Written every 0.6 s while the student types or marks, when the scoring guide opens, on
  leaving the screen, and when the app goes to the background.
- Leaving the task stops the clock. If `runningAt` is still there when the task is opened,
  Android closed the app while the clock ran (a student writing on paper lets the phone
  sleep), so the time since then is added and the clock goes on. After more than three
  hours it is not: the student had stopped.
- `guide` is a hash of the rubric. If the shipped guide changes, the marks are dropped
  (they might sit beside other rows) and the writing is kept.
- There is no cap on the number of drafts, and backups include them (optional key
  `freeResponseDrafts`): unlike a half-done lesson, they are the student's own work.
- A blank draft is removed. **Start over** and Reset remove drafts; importing a backup
  replaces them with the backup's.

## When it is written

`AppController` (`lib/app/app_controller.dart`) saves after every meaningful change:
finishing a lesson or review, editing a setting, completing onboarding. Each save
serializes the whole document — small at this scale (hundreds of entries).

## Surviving app updates (no data loss, no crash-on-load)

Updating the app must never wipe XP/streaks/mastery/settings or crash because the
stored data was written by an older (or newer) build. The strategy:

1. **Stable keys, no destructive bumps.** The `*.v1` keys are not changed casually.
   shared_preferences persists across app updates as long as the package id and
   signing key are unchanged, so install-over-install keeps the data. (Android also
   requires the `versionCode` in `pubspec.yaml` to only ever increase.)

2. **Additive schema.** New fields are *added* with safe defaults; existing fields
   keep their meaning. Reading a document re-serializes the full known shape, so a
   user's existing valid settings are preserved. A `"schema"` integer
   (`kProgressSchemaVersion` / `kProfileSchemaVersion`) is written for future
   migrations, but field-level tolerance handles ordinary additions without one.

3. **Defensive parsing — any valid setting is kept, invalid ones never crash.**
   Every `fromJson` uses the coercion helpers in
   `lib/domain/models/safe_json.dart`: a missing or wrong-typed field falls back to
   its default instead of throwing (e.g. `"1500"`/`1500.0` → `1500`, `"true"` →
   `true`, a null list → empty). A single corrupt collection entry is skipped rather
   than aborting the whole load. As a last resort, `ProgressRepository` wraps decode
   + parse in try/catch: unreadable progress → fresh `AppProgress`, unreadable
   profile → re-onboard. The app therefore boots cleanly no matter what is on disk.

4. **Old saves are forward-compatible.** A pre-rewards `game` blob (no `spentXp`,
   `streakFreezes`, chests, owned assets…) loads with those fields defaulted, so
   updating into the rewards release keeps all prior XP and streaks intact.

Coverage: `test/persistence/progress_repository_test.dart` → the *update resilience*
group (corrupt JSON, wrong types, partial corruption, unknown future fields, missing
rewards fields).

## Export / import (cross-device, cross-version)

**Settings → Backup & restore** exports all local state to a portable JSON backup
and imports it on another device or after a reinstall.

- The format is a versioned envelope (`lib/domain/models/backup.dart`): `format`
  magic string, `formatVersion`, `appVersion`, schema versions, `exportedAt`, plus
  the `profile` + `progress` + `onboarded` payload.
- **Cross-version aware:** import validates the magic string, warns (but still
  proceeds) if the backup came from a newer format/app version, and parses the
  payload through the same defensive `fromJson`s — so unknown/mistyped fields
  degrade gracefully instead of failing the import. A confirm screen summarizes the
  snapshot (XP, streak, lessons, unlocks) before it **replaces** current data.
- **Cross-platform:** export shares a `.json` file (share sheet) or copies to the
  clipboard; import reads a file (`file_picker`) or pastes from the clipboard.
- Pure codec (`encodeBackup`/`decodeBackup`) is unit-tested in
  `test/unit/backup_test.dart`; the device-to-device round trip is covered in
  `progress_repository_test.dart`.

## Reset

**Settings → Reset progress** calls `ProgressRepository.resetAll()`, which removes
every key above. The router then redirects to onboarding.

## Testing

`test/persistence/progress_repository_test.dart` round-trips the profile and full
progress document (xp, streak, lessons, mastery, review) through a fresh repository,
and `test/widget/full_flow_test.dart` proves state survives a simulated app restart
(re-pumping the app against the same store).
