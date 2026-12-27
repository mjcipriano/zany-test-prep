import 'safe_json.dart';

/// Schema stamp written into the `freeResponseDrafts.v1` document (see
/// docs/persistence.md). Parsing is field-tolerant, like the other documents.
const int kFreeResponseDraftsSchemaVersion = 1;

/// What a student has done so far on one free-response task: their writing,
/// the time used, and the marks they gave themselves.
class FreeResponseDraft {
  const FreeResponseDraft({
    required this.examId,
    required this.taskId,
    this.responses = const {},
    this.seconds = 0,
    this.runningAt,
    this.scoring = false,
    this.guide = '',
    this.marks = const {},
    this.saved = false,
  });

  final String examId;
  final String taskId;

  /// The text typed for each part, by the part's label.
  final Map<String, String> responses;

  /// Time on the clock when this draft was stored.
  final int seconds;

  /// When this draft was stored, if the clock was running then; null if not.
  /// Leaving the task stops the clock, so it is only still set on opening the
  /// task when Android has closed the app in between.
  final DateTime? runningAt;

  /// Longer than any task takes. If more time than this has gone by since
  /// [runningAt], the student has stopped work and not only put the phone down.
  static const maxAway = Duration(hours: 3);

  /// The time on the clock at [now]: a clock that was running has gone on
  /// while the app was closed. Null for a clock that stands still.
  int? secondsRunningOn(DateTime now) {
    final since = runningAt;
    if (since == null) return null;
    final away = now.difference(since);
    return away.isNegative || away > maxAway ? null : seconds + away.inSeconds;
  }

  /// Whether the scoring guide has been opened.
  final bool scoring;

  /// The fingerprint of the scoring guide that [marks] belong to.
  final String guide;

  /// The rubric rows ticked (`FreeResponsePart.mark`).
  final Set<String> marks;

  /// Whether this attempt's score, as marked now, has been saved.
  final bool saved;

  String get key => keyFor(examId, taskId);

  static String keyFor(String examId, String taskId) => '$examId/$taskId';

  /// Nothing worth keeping: no writing, no time, no scoring.
  bool get isBlank =>
      !scoring &&
      seconds == 0 &&
      runningAt == null &&
      marks.isEmpty &&
      responses.values.every((r) => r.trim().isEmpty);

  Map<String, dynamic> toJson() => {
    'exam': examId,
    'task': taskId,
    'responses': {
      for (final e in responses.entries)
        if (e.value.isNotEmpty) e.key: e.value,
    },
    'seconds': seconds,
    if (runningAt != null) 'runningAt': runningAt!.millisecondsSinceEpoch,
    'scoring': scoring,
    'guide': guide,
    'marks': marks.toList(),
    'saved': saved,
  };

  /// Returns null for an entry too broken to identify (no exam/task id).
  static FreeResponseDraft? fromJson(Object? raw) {
    final json = asMap(raw);
    final exam = asString(json['exam']);
    final task = asString(json['task']);
    if (exam.isEmpty || task.isEmpty) return null;
    final runningAt = asInt(json['runningAt']);
    return FreeResponseDraft(
      examId: exam,
      taskId: task,
      responses: {
        for (final e in asMap(json['responses']).entries)
          e.key: asString(e.value),
      },
      seconds: asInt(json['seconds']),
      runningAt: runningAt <= 0
          ? null
          : DateTime.fromMillisecondsSinceEpoch(runningAt),
      scoring: asBool(json['scoring']),
      guide: asString(json['guide']),
      marks: asStringList(json['marks']).toSet(),
      saved: asBool(json['saved']),
    );
  }
}

/// All free-response drafts (immutable; edits return a new one). There is no
/// cap: these are the student's own words, and a long essay is a few
/// kilobytes.
class FreeResponseDrafts {
  const FreeResponseDrafts([this.entries = const {}]);

  /// Keyed by [FreeResponseDraft.keyFor].
  final Map<String, FreeResponseDraft> entries;

  bool get isEmpty => entries.isEmpty;

  FreeResponseDraft? get(String examId, String taskId) =>
      entries[FreeResponseDraft.keyFor(examId, taskId)];

  /// Adds or replaces [draft]; a blank one is forgotten instead.
  FreeResponseDrafts put(FreeResponseDraft draft) => draft.isBlank
      ? remove(draft.examId, draft.taskId)
      : FreeResponseDrafts({...entries, draft.key: draft});

  FreeResponseDrafts remove(String examId, String taskId) {
    final key = FreeResponseDraft.keyFor(examId, taskId);
    if (!entries.containsKey(key)) return this;
    return FreeResponseDrafts({...entries}..remove(key));
  }

  Map<String, dynamic> toJson() => {
    'schema': kFreeResponseDraftsSchemaVersion,
    'drafts': entries.values.map((d) => d.toJson()).toList(),
  };

  /// Defensive: a corrupt entry is skipped rather than failing the load.
  factory FreeResponseDrafts.fromJson(Map<String, dynamic> json) {
    final map = <String, FreeResponseDraft>{};
    for (final raw in asList(json['drafts'])) {
      final d = FreeResponseDraft.fromJson(raw);
      if (d != null) map[d.key] = d;
    }
    return FreeResponseDrafts(map);
  }
}
