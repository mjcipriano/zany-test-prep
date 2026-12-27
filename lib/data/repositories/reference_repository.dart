import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import '../../domain/models/reference_sheet.dart';
import 'content_repository.dart' show AssetReader;

/// Loads the reference sheets from content/reference/ (written by
/// tools/make_reference.py). They are shipped as they are, not through the
/// exam bundles, because one sheet can serve several exams.
class ReferenceRepository {
  ReferenceRepository({AssetReader? reader})
    : _reader = reader ?? rootBundle.loadString;

  final AssetReader _reader;
  final Map<String, ReferenceSheet> _sheets = {};
  ReferenceIndex? _index;

  Future<Map<String, dynamic>> _read(String name) async =>
      jsonDecode(await _reader('content/reference/$name.json'))
          as Map<String, dynamic>;

  Future<ReferenceIndex> index() async =>
      _index ??= ReferenceIndex.fromJson(await _read('index'));

  Future<ReferenceSheet> sheet(String id) async =>
      _sheets[id] ??= ReferenceSheet.fromJson(await _read(id));
}
