import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/data/repositories/content_repository.dart';
import 'package:zany_test_prep/domain/models/free_response.dart';

// Free-response tasks for tests (test/fixtures/free_response.json), so that
// they do not depend on the content the app ships. AP U.S. History has a task
// with seven documents, one with three parts and one without sources; AP
// Physics 1 has one with a graph and a graph in its model answer; AP Computer
// Science Principles has one with programs in both places.

final Map<String, dynamic> _tasks =
    jsonDecode(File('test/fixtures/free_response.json').readAsStringSync())
        as Map<String, dynamic>;

/// The fixture's tasks for [examId], parsed.
List<FreeResponseTask> fixtureTasks(String examId) =>
    FreeResponseTask.listFromJson(_tasks[examId]);

/// The real bundles with the fixture's tasks in place of their own, or with
/// no tasks at all.
ContentRepository repositoryWithTasks({bool tasks = true}) => ContentRepository(
  reader: (path) async {
    final raw = File(path).readAsStringSync();
    if (!path.endsWith('.bundle.json')) return raw;
    final examId = path.split('/').last.split('.').first;
    final bundle = jsonDecode(raw) as Map<String, dynamic>;
    bundle.remove('free_response');
    if (tasks) bundle['free_response'] = _tasks[examId];
    return jsonEncode(bundle);
  },
);

/// Scrolls the page until [finder] is built and near the middle of the
/// screen, wherever the page was before.
Future<void> reveal(WidgetTester tester, Finder finder) async {
  final page = find.byType(Scrollable).first;
  final position = tester.state<ScrollableState>(page).position;
  if (finder.evaluate().isEmpty) {
    position.jumpTo(0);
    await tester.pump();
  }
  // Moved directly, not dragged: a long passage scrolls inside its own panel,
  // which would take a drag that starts on it.
  while (finder.evaluate().isEmpty &&
      position.pixels < position.maxScrollExtent) {
    position.jumpTo(min(position.pixels + 300, position.maxScrollExtent));
    await tester.pump();
  }
  await Scrollable.ensureVisible(tester.element(finder), alignment: 0.5);
  await tester.pumpAndSettle();
}

/// Scrolls to the widget with key [key] and taps it.
Future<void> tapKey(WidgetTester tester, String key) async {
  final finder = find.byKey(Key(key));
  await reveal(tester, finder);
  await tester.tap(finder);
  await tester.pumpAndSettle();
}
