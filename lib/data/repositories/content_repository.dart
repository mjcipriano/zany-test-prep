import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import '../../domain/models/content_bundle.dart';
import '../../domain/models/exam.dart';
import 'json_asset.dart';

/// Loads offline content bundles from assets/content/.
///
/// Bundles are parsed in a background isolate unless a test supplies a
/// [reader]; see [loadJsonAsset].
class ContentRepository {
  ContentRepository({this.reader, this.readBytes});

  final AssetReader? reader;
  final AssetBytesReader? readBytes;

  /// Loads by exam id, finished or under way.
  final Map<String, Future<ContentBundle>> _bundles = {};

  /// The enabled exams (from assets/content/exams.json). Tolerates both the
  /// legacy `{"enabled": ["sat"]}` shape and the richer
  /// `{"enabled": [...], "exams": [{id, name, display_name, tagline}]}` shape.
  Future<List<ExamInfo>> enabledExams() async {
    final raw = await (reader ?? rootBundle.loadString)(
      'assets/content/exams.json',
    );
    final json = jsonDecode(raw) as Map<String, dynamic>;
    final enabled = (json['enabled'] as List? ?? const [])
        .map((e) => e.toString())
        .toSet();
    final described = (json['exams'] as List? ?? const [])
        .map(ExamInfo.fromJson)
        .where((e) => e.id.isNotEmpty && enabled.contains(e.id))
        .toList();
    final seen = described.map((e) => e.id).toSet();
    return [
      ...described,
      for (final id in enabled)
        if (!seen.contains(id)) ExamInfo.fromJson(id),
    ];
  }

  /// Just the enabled exam ids, in exams.json order.
  Future<List<String>> enabledExamIds() async =>
      (await enabledExams()).map((e) => e.id).toList();

  /// Loads (and caches) an exam's bundle: everything but its practice bank,
  /// for which see [loadAll]. Two calls at the same time share one load; a
  /// load that fails is forgotten, so it can be tried again.
  Future<ContentBundle> loadBundle(String examId) async {
    final loading = _bundles.putIfAbsent(
      examId,
      () => loadJsonAsset(
        'assets/content/$examId.bundle.json',
        ContentBundle.fromJson,
        reader: reader,
        readBytes: readBytes,
      ),
    );
    try {
      return await loading;
    } catch (_) {
      _bundles.removeWhere((_, load) => identical(load, loading));
      rethrow;
    }
  }

  /// Loads an exam with its practice bank. The bank is not cached: it is big,
  /// and whoever shows the exam holds on to it.
  Future<ContentBundle> loadAll(String examId) async {
    final bundle = await loadBundle(examId);
    if (bundle.complete) return bundle;
    final bank = await loadJsonAsset(
      'assets/content/$examId.bank.json',
      QuestionBank.fromJson,
      reader: reader,
      readBytes: readBytes,
    );
    return bundle.withBank(bank);
  }
}
