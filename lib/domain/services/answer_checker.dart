import '../models/question.dart';

/// A typed answer, read by the entry rules of the digital SAT, PSAT/NMSQT and
/// PSAT 8/9 (docs/fact-checks/v320-typed.md): digits, a decimal point, a minus
/// sign and a slash, in a field of five characters, or six with a minus sign.
class TypedEntry {
  const TypedEntry._({this.value, this.text = '', this.note});

  /// The number, or null when the entry is not one number that can be read.
  final double? value;

  /// The number as the test's field would hold it: no symbols, no commas.
  final String text;

  /// What the student should know before checking the answer, or null.
  final String? note;

  /// Characters the test's answer field holds, not counting a minus sign.
  static const room = 5;

  static final _number = RegExp(r'^[+-]?(\d+\.?\d*|\.\d+)$');
  static final _grouped = RegExp(r'^-?\d{1,3}(,\d{3})+(\.\d*)?$');
  static final _mixed = RegExp(r'^(-?)(\d+)(?:\s+|\s*-\s*)(\d+)\s*/\s*(\d+)$');
  static final _unfinished = RegExp(r'^[+-]?\.?$|^[+-]?[\d.]+\s*/\s*-?$');

  static const _onlyNumbers =
      'Type the number only: digits, a decimal point, a minus sign or a '
      'fraction slash. Leave out units and words.';

  /// Reads [input]. A dollar sign, a percent sign and commas between
  /// thousands are not taken by the test; here they are ignored, with a note.
  factory TypedEntry.read(String input) {
    var t = input
        .trim()
        .replaceAll(RegExp('[−–]'), '-')
        .replaceAll(RegExp('[⁄∕]'), '/');
    if (_unfinished.hasMatch(t)) return const TypedEntry._();
    final mixed = _mixed.firstMatch(t);
    if (mixed != null) return _readMixed(mixed);
    String? note;
    if (t.contains(r'$')) {
      t = t.replaceFirst(RegExp(r'\$\s*'), '');
      note = r'Leave out the $ sign: the test does not take it.';
    }
    if (t.endsWith('%')) {
      t = t.substring(0, t.length - 1).trimRight();
      note =
          'Leave out the % sign. If the question asks for a percent, type 45 '
          'for 45%.';
    }
    if (_grouped.hasMatch(t)) {
      t = t.replaceAll(',', '');
      note = 'Leave out the comma: type ${shown(t)}.';
    }
    final parts = t.split('/').map((p) => p.trim()).toList();
    if (parts.length > 2 || !parts.every(_number.hasMatch)) {
      return TypedEntry._(
        note: t.contains(',')
            ? 'Type one answer only, without commas.'
            : RegExp(r'^[\d./-]+(\s+[\d./-]+)+$').hasMatch(t)
            ? 'Type one number, without spaces.'
            : _onlyNumbers,
      );
    }
    var value = double.parse(_plain(parts.first));
    if (parts.length == 2) {
      final bottom = double.parse(_plain(parts.last));
      if (bottom == 0) {
        return const TypedEntry._(note: 'A fraction cannot be over 0.');
      }
      value /= bottom;
    }
    final text = parts.join('/');
    if (note == null && _length(text) > room) {
      final ways = roundedToFit(value).map(shown).join(' or ');
      note =
          'The field on the test holds $room characters, or ${room + 1} with a '
          'minus sign.${ways.isEmpty ? '' : ' Type $ways.'}';
    }
    return TypedEntry._(value: value, text: text, note: note);
  }

  /// "3 1/2": the directions of the test ask for 7/2 or 3.5, and say that
  /// neither "3 1/2" nor "31/2" gets credit.
  static TypedEntry _readMixed(RegExpMatch m) {
    final sign = m.group(1)!;
    final whole = m.group(2)!, top = m.group(3)!, bottom = m.group(4)!;
    final below = int.tryParse(bottom) ?? 0;
    if (below == 0) {
      return const TypedEntry._(note: 'A fraction cannot be over 0.');
    }
    final above = int.parse(whole) * below + int.parse(top);
    final decimal = _ending(above / below);
    return TypedEntry._(
      note:
          'The test does not take mixed numbers: $whole $top/$bottom gets no '
          'credit there. Type ${shown('$sign$above/$below')}'
          '${decimal == null ? '' : ' or ${shown('$sign$decimal')}'}.',
    );
  }

  /// Dart reads neither "5." nor ".5" with a plus sign the way people do.
  static String _plain(String t) =>
      t.endsWith('.') ? t.substring(0, t.length - 1) : t;

  static int _length(String t) =>
      t.startsWith('-') || t.startsWith('+') ? t.length - 1 : t.length;

  /// [v] as a decimal, if it ends within the room of the field.
  static String? _ending(double v) {
    for (var places = 0; places < room; places++) {
      final s = v.toStringAsFixed(places);
      if ((double.parse(s) - v).abs() < 1e-9) {
        return _length(s.replaceFirst(RegExp(r'^0(?=\.)'), '')) <= room
            ? s
            : null;
      }
    }
    return null;
  }

  /// [v] rounded to fill the field: .6667 and 0.667 for 2/3, 33.33 for 100/3.
  static List<String> roundedToFit(double v) {
    final sign = v < 0 ? '-' : '';
    final size = v.abs();
    if (size < 1) {
      final four = size.toStringAsFixed(4), three = size.toStringAsFixed(3);
      return [
        if (four.startsWith('0')) '$sign${four.substring(1)}',
        if (three.startsWith('0')) '$sign$three',
      ];
    }
    final places = room - 1 - size.truncate().toString().length;
    return places < 1 ? const [] : ['$sign${size.toStringAsFixed(places)}'];
  }

  /// A number as the app prints it, with a true minus sign.
  static String shown(String t) => t.replaceAll('-', '−');
}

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
  /// any of several right values, equivalent fractions and decimals, numeric
  /// values within tolerance, and a decimal rounded or cut off to fill the
  /// answer field.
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
    final entry = TypedEntry.read(cleaned);
    return _targets(ans).any((t) => _matches(entry, t, ans.tolerance));
  }

  /// Whether [input] can be graded: some text, and for a numeric answer one
  /// that reads as a number. A mixed number or "12 cm" is not marked wrong;
  /// the field says how to type it.
  bool canCheck(Question q, String input) {
    if (input.trim().isEmpty) return false;
    return !(q.answer?.isNumeric ?? false) ||
        TypedEntry.read(input).value != null;
  }

  /// What went wrong with a wrong typed answer, when it can be told: a common
  /// mistake the question names, or a decimal rounded before the field is full.
  String? explainMiss(Question q, String input) {
    final ans = q.answer;
    if (ans == null || !ans.isNumeric || checkProduced(q, input)) return null;
    final entry = TypedEntry.read(input);
    final value = entry.value;
    if (value == null) return null;
    for (final m in ans.mistakes) {
      if (_matches(entry, m.value.toDouble(), 0)) return m.note;
    }
    final places = _places(entry.text);
    if (places == null) return null;
    for (final t in _targets(ans)) {
      if (!_isRoundingOf(value, t, places)) continue;
      final ways = TypedEntry.roundedToFit(
        t,
      ).map(TypedEntry.shown).join(' or ');
      return 'This is rounded too early. Fill the field: type $ways.';
    }
    return null;
  }

  static List<double> _targets(ProducedAnswer ans) => [
    if (ans.value != null) ans.value!.toDouble(),
    for (final a in ans.accepted) ?parseNumeric(a),
  ];

  /// Whether [entry] stands for [target]: the number itself, or a long decimal
  /// rounded or cut off to fill the answer field, as the real tests allow
  /// (0.666 or .6667 for 2/3), when the content sets no [tolerance] of its own.
  static bool _matches(TypedEntry entry, double target, double tolerance) {
    final value = entry.value;
    if (value == null) return false;
    if ((value - target).abs() <= (tolerance > 0 ? tolerance : 1e-6)) {
      return true;
    }
    final places = _places(entry.text);
    return tolerance <= 0 &&
        places != null &&
        TypedEntry._length(entry.text) >= TypedEntry.room &&
        _isRoundingOf(value, target, places);
  }

  /// Digits after the decimal point, or null when there is none.
  static int? _places(String text) {
    if (text.contains('/') || !text.contains('.')) return null;
    return text.length - text.indexOf('.') - 1;
  }

  /// Whether [v] is [target] rounded or cut off after [places] decimals.
  static bool _isRoundingOf(double v, double target, int places) {
    var scale = 1.0;
    for (var i = 0; i < places; i++) {
      scale *= 10;
    }
    final up = (target * scale).roundToDouble() / scale;
    final nudge = target >= 0 ? 1e-9 : -1e-9;
    final cut = (target * scale + nudge).truncateToDouble() / scale;
    return (v - up).abs() < 1e-9 || (v - cut).abs() < 1e-9;
  }

  /// True regardless of question type — convenience for the lesson engine.
  bool isCorrect(Question q, {String? choiceId, String? produced}) {
    if (q.type.isStudentProduced) {
      return checkProduced(q, produced ?? '');
    }
    return checkChoice(q, choiceId);
  }

  /// Parses a number from "12", "-3.5", "50%" or a fraction like "3/4".
  static double? parseNumeric(String s) => TypedEntry.read(s).value;
}
