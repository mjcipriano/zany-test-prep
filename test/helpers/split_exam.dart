import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:zany_test_prep/data/repositories/content_repository.dart';

/// Serves the shipped exams in two files, as tools/exam_files.py writes them,
/// and can hold a practice bank back or fail to deliver it.
class BankDesk {
  /// Banks that arrive only when their completer completes, by exam id.
  final Map<String, Completer<void>> held = {};

  /// Exams whose bank cannot be read.
  final Set<String> broken = {};

  /// The banks asked for, in order.
  final List<String> asked = [];

  late final repository = ContentRepository(reader: _read);

  static final Map<String, (String, String)> _parts = {};

  Future<String> _read(String path) async {
    final [exam, part, ...] = path.split('/').last.split('.');
    if (exam == 'exams') return File(path).readAsStringSync();
    final (bundle, bank) = _parts.putIfAbsent(exam, () => _split(exam));
    if (part == 'bundle') return bundle;
    asked.add(exam);
    await held[exam]?.future;
    if (broken.contains(exam)) throw FileSystemException('no bank', path);
    return bank;
  }

  static (String, String) _split(String exam) {
    Map<String, dynamic> read(String part) =>
        jsonDecode(File('assets/content/$exam.$part.json').readAsStringSync())
            as Map<String, dynamic>;
    final whole = read('bundle');
    final questions = [
      ...(whole['questions'] as List),
      if (whole['bank'] != null) ...(read('bank')['questions'] as List),
    ].cast<Map<String, dynamic>>();
    final inLessons = {
      for (final lesson in (whole['lessons'] as List).cast<Map>())
        ...(lesson['question_ids'] as List),
    };
    bool first(Map<String, dynamic> q) => inLessons.contains(q['question_id']);
    final bank = [
      for (final q in questions)
        if (!first(q)) q,
    ];
    return (
      jsonEncode({
        ...whole,
        'questions': questions.where(first).toList(),
        'bank': bank.length,
      }),
      jsonEncode({'questions': bank}),
    );
  }
}
