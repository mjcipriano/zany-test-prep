import 'package:flutter_test/flutter_test.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/adaptive_fixtures.dart';
import '../helpers/free_response_fixtures.dart';

// The free-response tasks the app ships: every AP course has some, and each
// opens, shows its scoring guide and its first model answer on a phone
// without an error (an overflowing row counts as one).

const _courses = [
  'apcalcab',
  'apcalcbc',
  'apprecalc',
  'apstats',
  'apphysics1',
  'apchem',
  'apbio',
  'apes',
  'apush',
  'apworld',
  'apeuro',
  'apgov',
  'aphug',
  'appsych',
  'apmacro',
  'apmicro',
  'apcsp',
  'aplang',
  'aplit',
];

void main() {
  test('every AP course has tasks, and no id is used twice', () {
    final ids = <String>{};
    for (final exam in _courses) {
      final tasks = realBundle(exam).freeResponse;
      expect(tasks, isNotEmpty, reason: exam);
      for (final task in tasks) {
        expect(ids.add('$exam ${task.id}'), isTrue, reason: task.id);
        final labels = task.parts.map((p) => p.label).toSet();
        expect(labels, hasLength(task.parts.length), reason: task.id);
        expect(task.points, greaterThan(0), reason: task.id);
        expect(task.parts.every((p) => p.hasAnswer), isTrue, reason: task.id);
      }
    }
  });

  for (final exam in _courses) {
    testWidgets('$exam tasks open and score', (tester) async {
      await pumpPhone(
        tester,
        store: a11yStore(examId: exam, diagnosticDone: true),
      );
      for (final task in realBundle(exam).freeResponse) {
        await openRoute(tester, '/free-response/${task.id}');
        expect(find.text(task.title), findsWidgets, reason: task.id);
        await tapKey(tester, 'frq-show-guide');
        await tapKey(tester, 'frq-answer-${task.parts.first.label}');
        expect(tester.takeException(), isNull, reason: '$exam ${task.id}');
        appRouter(tester).go('/home');
        await tester.pumpAndSettle();
      }
    });
  }
}
