import '../models/question.dart';

/// Checks user answers against the correct answer for any question type.
class AnswerChecker {
  const AnswerChecker();

  /// True if [choiceId] is the correct multiple-choice option.
  bool checkChoice(Question q, String? choiceId) {
    if (choiceId == null) return false;
    return choiceId == q.correctChoice;
  }

  /// True if [input] is an acceptable student-produced (grid-in) answer.
  ///
  /// Accepts: exact matches against the `accepted` list (whitespace-trimmed),
  /// numeric values within tolerance, equivalent fractions/decimals, and a
  /// decimal rounded or truncated to fill the answer field.
  bool checkProduced(Question q, String input) {
    final ans = q.answer;
    if (ans == null) return false;
    final cleaned = input.trim();
    if (cleaned.isEmpty) return false;

    // Exact accepted-string match (covers string answers and canonical forms).
    for (final a in ans.accepted) {
      if (a.trim() == cleaned) return true;
    }
    if (!ans.isNumeric) return false;

    final parsed = parseNumeric(cleaned);
    if (parsed == null) return false;

    // Compare against the numeric value (and any numeric accepted forms).
    final targets = <double>[];
    if (ans.value != null) targets.add(ans.value!.toDouble());
    for (final a in ans.accepted) {
      final p = parseNumeric(a);
      if (p != null) targets.add(p);
    }
    final tol = ans.tolerance > 0 ? ans.tolerance : 1e-6;
    for (final t in targets) {
      if ((parsed - t).abs() <= tol) return true;
    }
    // The real tests take a long decimal rounded or cut off to fill the
    // answer field (0.666 or .6667 for 2/3), so the same is accepted here
    // when the content sets no tolerance of its own.
    if (ans.tolerance <= 0 && _fillsField(cleaned)) {
      final places = cleaned.length - cleaned.indexOf('.') - 1;
      var scale = 1.0;
      for (var i = 0; i < places; i++) {
        scale *= 10;
      }
      for (final t in targets) {
        final up = (t * scale).roundToDouble() / scale;
        final nudge = t >= 0 ? 1e-9 : -1e-9;
        final cut = (t * scale + nudge).truncateToDouble() / scale;
        if ((parsed - up).abs() < 1e-9) return true;
        if ((parsed - cut).abs() < 1e-9) return true;
      }
    }
    return false;
  }

  /// True for a decimal long enough to fill the answer field: five
  /// characters or more, not counting a minus sign ("0.666", ".6667").
  static bool _fillsField(String s) {
    var t = s.replaceAll('−', '-');
    if (t.startsWith('-')) t = t.substring(1);
    if (t.contains('/') || t.contains('%')) return false;
    return t.contains('.') && t.length >= 5;
  }

  /// True regardless of question type — convenience for the lesson engine.
  bool isCorrect(Question q, {String? choiceId, String? produced}) {
    if (q.type.isStudentProduced) {
      return checkProduced(q, produced ?? '');
    }
    return checkChoice(q, choiceId);
  }

  /// Parses a number from "12", "-3.5", or a fraction like "3/4".
  static double? parseNumeric(String s) {
    final t = s.trim().replaceAll('−', '-');
    if (t.isEmpty) return null;
    final slash = t.indexOf('/');
    if (slash > 0) {
      final num = double.tryParse(t.substring(0, slash).trim());
      final den = double.tryParse(t.substring(slash + 1).trim());
      if (num == null || den == null || den == 0) return null;
      return num / den;
    }
    // Strip a trailing percent sign if present.
    final pct = t.endsWith('%');
    final core = pct ? t.substring(0, t.length - 1).trim() : t;
    final v = double.tryParse(core);
    return v;
  }
}
