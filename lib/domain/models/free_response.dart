import 'fingerprint.dart';
import 'question.dart';
import 'safe_json.dart';

/// One row of a scoring guide: what a response must do to earn [points].
class RubricRow {
  const RubricRow({required this.points, required this.text});

  final int points;
  final String text;

  /// Null for a row without text. A row is worth at least one point.
  static RubricRow? fromJson(Object? raw) {
    final json = asMap(raw);
    final text = asString(json['text']).trim();
    if (text.isEmpty) return null;
    final points = asInt(json['points'], 1);
    return RubricRow(points: points < 1 ? 1 : points, text: text);
  }
}

/// One lettered part of a task, with its rows of the scoring guide and a
/// model answer. An essay is a single part.
class FreeResponsePart {
  const FreeResponsePart({
    required this.label,
    required this.prompt,
    required this.rubric,
    required this.answer,
    this.answerStimulus,
  });

  /// "A", "B(i)"; unique within the task, so that a student's writing and
  /// marks can be stored under it.
  final String label;
  final String prompt;
  final List<RubricRow> rubric;
  final String answer;

  /// Something drawn that belongs to the model answer, such as a correctly
  /// labeled graph.
  final Stimulus? answerStimulus;

  bool get hasAnswer => answer.isNotEmpty || answerStimulus != null;

  int get points => rubric.fold(0, (sum, row) => sum + row.points);

  /// The name a student's mark for row [row] is stored under.
  String mark(int row) => '$label.$row';

  /// The points of the rows ticked in [marks].
  int earned(Set<String> marks) {
    var sum = 0;
    for (final (i, row) in rubric.indexed) {
      if (marks.contains(mark(i))) sum += row.points;
    }
    return sum;
  }
}

/// A free-response task: a prompt in parts, its sources, and a scoring guide
/// the student applies to their own work (the app cannot grade writing).
///
/// Comes from the optional `free_response` list of a content bundle; the
/// format is described in docs/content.md.
class FreeResponseTask {
  const FreeResponseTask({
    required this.id,
    required this.kind,
    required this.title,
    required this.minutes,
    required this.skill,
    required this.parts,
    this.calculator,
    this.directions = '',
    this.stimulus,
    this.tips = const [],
  });

  /// Unique within the exam.
  final String id;

  /// The exam's own name for the task type ("Document-Based Question").
  final String kind;
  final String title;

  /// Suggested time.
  final int minutes;
  final String skill;
  final List<FreeResponsePart> parts;

  /// Whether a calculator is allowed; null when the task does not say.
  final bool? calculator;
  final String directions;

  /// Anything the app can draw above a question; a `set` holds several
  /// documents.
  final Stimulus? stimulus;

  /// Common mistakes, shown with the scoring guide.
  final List<String> tips;

  int get points => parts.fold(0, (sum, part) => sum + part.points);

  /// The points of all rows ticked in [marks].
  int earned(Set<String> marks) =>
      parts.fold(0, (sum, part) => sum + part.earned(marks));

  /// A hash of the scoring guide. Marks saved against another version of the
  /// guide may sit beside the wrong rows, so they are dropped.
  String get guideFingerprint {
    final rows = [
      for (final part in parts)
        for (final (i, row) in part.rubric.indexed)
          '${part.mark(i)}|${row.points}|${row.text}',
    ];
    return fnv1a(rows.join('\n'));
  }

  /// Null for a task that could not be shown: no id, or no part with a
  /// prompt. A stimulus that cannot be read is left out.
  static FreeResponseTask? fromJson(Object? raw) {
    final json = asMap(raw);
    final id = asString(json['id']).trim();
    final parts = _parts(json['parts']);
    if (id.isEmpty || parts.isEmpty) return null;
    final calculator = json['calculator'];
    return FreeResponseTask(
      id: id,
      kind: asString(json['kind'], 'Free response'),
      title: asString(json['title'], 'Free response'),
      minutes: asInt(json['minutes'], 15),
      skill: asString(json['skill']),
      parts: parts,
      calculator: calculator == null ? null : asBool(calculator),
      directions: asString(json['directions']).trim(),
      stimulus: _stimulus(json['stimulus']),
      tips: asStringList(json['tips']),
    );
  }

  /// The readable tasks of a bundle's `free_response` list, in order; a
  /// repeated id is left out. Anything but a list gives none.
  static List<FreeResponseTask> listFromJson(Object? raw) {
    final seen = <String>{};
    return [
      for (final task in asList(raw).map(fromJson))
        if (task != null && seen.add(task.id)) task,
    ];
  }

  static List<FreeResponsePart> _parts(Object? raw) {
    final out = <FreeResponsePart>[];
    for (final (i, entry) in asList(raw).indexed) {
      final json = asMap(entry);
      final prompt = asString(json['prompt']).trim();
      if (prompt.isEmpty) continue;
      final label = asString(json['label']).trim();
      final taken = label.isEmpty || out.any((p) => p.label == label);
      out.add(
        FreeResponsePart(
          label: taken ? '${i + 1}' : label,
          prompt: prompt,
          rubric: [
            for (final row in asList(json['rubric']).map(RubricRow.fromJson))
              if (row != null) row,
          ],
          answer: asString(json['answer']).trim(),
          answerStimulus: _stimulus(json['answer_stimulus']),
        ),
      );
    }
    return out;
  }

  static Stimulus? _stimulus(Object? raw) {
    if (raw is! Map) return null;
    try {
      return Stimulus.fromJson(raw.cast<String, dynamic>());
    } catch (_) {
      return null;
    }
  }
}

/// [tasks] grouped by [FreeResponseTask.kind], in the order the kinds first
/// appear.
Map<String, List<FreeResponseTask>> tasksByKind(List<FreeResponseTask> tasks) {
  final out = <String, List<FreeResponseTask>>{};
  for (final task in tasks) {
    out.putIfAbsent(task.kind, () => []).add(task);
  }
  return out;
}
