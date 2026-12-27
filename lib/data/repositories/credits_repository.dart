import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import '../../domain/models/credit.dart';
import '../../domain/models/exam.dart';
import '../../domain/models/safe_json.dart';
import 'json_asset.dart' show AssetReader;

/// Reads what the app owes to others from the files that record it: the
/// ledgers of the pictures used as sources (`content/images/<exam>.json`,
/// written with the pictures) and `content/credits.json` for the rest.
class CreditsRepository {
  CreditsRepository({AssetReader? reader})
    : _reader = reader ?? rootBundle.loadString;

  final AssetReader _reader;

  static List<Map<String, dynamic>> _maps(Object? list) => [
    for (final e in list is List ? list : const [])
      if (e is Map) e.cast<String, dynamic>(),
  ];

  /// The pictures of an exam. Most exams have none, and no ledger.
  Future<List<Credit>> _pictures(String examId) async {
    final String text;
    try {
      text = await _reader('content/images/$examId.json');
    } catch (_) {
      return const [];
    }
    return [for (final e in _maps(jsonDecode(text))) Credit.fromPicture(e)]
      ..sort((a, b) => a.name.compareTo(b.name));
  }

  /// The groups of `content/credits.json`, then the pictures, one group for
  /// each exam that has some. [exams] gives the exams' names and their order.
  Future<List<CreditGroup>> load(List<ExamInfo> exams) async => [
    for (final group in _maps(
      jsonDecode(await _reader('content/credits.json')),
    ))
      CreditGroup(
        title: asString(group['title']),
        credits: [for (final e in _maps(group['items'])) Credit.fromJson(e)],
      ),
    for (final exam in exams)
      CreditGroup(
        title: 'Pictures: ${exam.name}',
        credits: await _pictures(exam.id),
      ),
  ].where((group) => group.credits.isNotEmpty).toList();
}
