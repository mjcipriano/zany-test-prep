import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';
import 'package:zany_test_prep/features/lessons/figure_view.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';

// The free-response feature on a 360x780 phone, with the tasks of
// test/fixtures/free_response.json.

Future<void> _leave(WidgetTester tester) async {
  await tester.pageBack();
  await tester.pumpAndSettle();
}

Future<MemoryStore> _open(
  WidgetTester tester,
  String route, {
  String examId = 'apush',
  double textScale = 1.0,
  bool tasks = true,
}) async {
  final store = a11yStore(examId: examId);
  await pumpPhone(
    tester,
    store: store,
    textScale: textScale,
    content: repositoryWithTasks(tasks: tasks),
  );
  if (route != '/home') await openRoute(tester, route);
  return store;
}

void main() {
  setUpAll(() async {
    if (kRealFontsAvailable) await loadRealFonts();
  });

  testWidgets('from home: write, leave, come back, score, save', (
    tester,
  ) async {
    final store = await _open(tester, '/home');
    final xp = ProgressRepository(store).loadProgress().game.totalXp;
    await tapKey(tester, 'free-response-card');
    expect(find.text('DOCUMENT-BASED QUESTION'), findsOneWidget);
    expect(find.text('60 min • 7 points'), findsOneWidget);
    await tapKey(tester, 'frq-task-saq-ten-hours');
    expect(find.textContaining('not a released exam'), findsOneWidget);

    // The clock is optional: start it, let it run, pause it.
    await tester.tap(find.text('Start clock • 12 min'));
    await tester.pump(const Duration(seconds: 65));
    expect(find.text('1:05 of 12 min'), findsOneWidget);
    await tester.tap(find.text('1:05 of 12 min'));
    await tester.pumpAndSettle();

    final field = find.byKey(const Key('frq-response-A'));
    await reveal(tester, field);
    await tester.enterText(field, 'Time belongs to the worker.');
    await _leave(tester);
    expect(find.text('In progress'), findsOneWidget);

    // Back again: the words and the time are still there.
    await tapKey(tester, 'frq-task-saq-ten-hours');
    expect(find.text('1:05 of 12 min'), findsOneWidget);
    await reveal(tester, field);
    expect(find.text('Time belongs to the worker.'), findsOneWidget);

    await tapKey(tester, 'frq-show-guide');
    expect(find.text('You mark your own work'), findsOneWidget);
    expect(find.textContaining('1:05 of 12 suggested'), findsOneWidget);
    expect(find.text('0 of 3 points'), findsOneWidget);
    await tapKey(tester, 'frq-row-A.0');
    expect(find.text('Time belongs to the worker.'), findsOneWidget);
    expect(find.text('1 of 3 points'), findsOneWidget);
    expect(find.textContaining('buy only a part'), findsNothing);
    await tapKey(tester, 'frq-answer-A');
    expect(find.textContaining('buy only a part'), findsOneWidget);
    await tapKey(tester, 'frq-row-C.0');
    await tapKey(tester, 'frq-row-B.0');
    await tapKey(tester, 'frq-row-B.0'); // and off again
    expect(find.text('2 of 3 points'), findsOneWidget);

    await tester.tap(find.text('Save score'));
    await tester.pumpAndSettle();
    expect(find.text('Score saved: 2 of 3. +20 XP'), findsOneWidget);
    final saved = ProgressRepository(store).loadProgress();
    final score = saved.freeResponseScore('apush', 'saq-ten-hours')!;
    expect((score.best, score.last, score.total), (2, 2, 3));
    expect(saved.game.totalXp, xp + 20);

    await tester.tap(find.text('Done'));
    await tester.pumpAndSettle();
    expect(find.text('Best 2 of 3'), findsOneWidget);
    expect(find.text('In progress'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('works on paper: score with nothing typed, then start over', (
    tester,
  ) async {
    final store = await _open(tester, '/free-response/leq-canals');
    expect(find.text('Sources'), findsNothing);
    await tapKey(tester, 'frq-show-guide');
    await reveal(tester, find.textContaining('Nothing typed here'));
    await tapKey(tester, 'frq-row-A.2');
    expect(find.text('2 of 6 points'), findsOneWidget);
    await _leave(tester);

    // Marks not yet saved are part of the draft.
    expect(ProgressRepository(store).loadDrafts().isEmpty, isFalse);
    await openRoute(tester, '/free-response/leq-canals');
    expect(find.text('2 of 6 points'), findsOneWidget);
    await reveal(tester, find.text('Start over'));
    await tester.tap(find.text('Start over'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Clear it'));
    await tester.pumpAndSettle();
    expect(find.text('Start clock • 40 min'), findsOneWidget);
    expect(ProgressRepository(store).loadDrafts().isEmpty, isTrue);
  });

  testWidgets('the clock runs past the suggested time and blocks nothing', (
    tester,
  ) async {
    await _open(tester, '/free-response/saq-ten-hours');
    await tester.tap(find.byKey(const Key('frq-clock')));
    await tester.pump(const Duration(minutes: 13));
    expect(find.text('13:00 • 1:00 over'), findsOneWidget);
    await tapKey(tester, 'frq-show-guide');
    expect(find.text('0 of 3 points'), findsOneWidget);
  });

  testWidgets('seven documents open one at a time, on the page and in the '
      'sheet', (tester) async {
    await _open(tester, '/free-response/dbq-mill-town');
    final first = find.byKey(const Key('frq-source-0'));
    await reveal(tester, first);
    expect(find.textContaining('before the light'), findsOneWidget);
    final closed = tester.getSize(first).height;
    await tapKey(tester, 'frq-source-0');
    expect(tester.getSize(first).height, greaterThan(closed));

    // The sheet shows the same state; what is opened there stays open.
    await tester.tap(find.text('Sources'));
    await tester.pumpAndSettle();
    final sheet = find.byKey(const Key('frq-sources-sheet'));
    expect(sheet, findsOneWidget);
    await tester.tap(
      find.descendant(of: sheet, matching: find.text('Open all')),
    );
    await tester.pumpAndSettle();
    expect(
      find.descendant(of: sheet, matching: find.text('Close all')),
      findsOneWidget,
    );
    await tester.tap(find.byTooltip('Back to the task'));
    await tester.pumpAndSettle();
    await reveal(tester, find.byType(DataTable));
    expect(find.text(r'$2.85'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('programs show as code in a source list and in an answer', (
    tester,
  ) async {
    await _open(tester, '/free-response/written-tally', examId: 'apcsp');
    expect(find.byType(CodeCard), findsNothing);
    await tapKey(tester, 'frq-source-1');
    expect(find.byType(CodeCard), findsOneWidget);
    await tapKey(tester, 'frq-show-guide');
    expect(find.byType(CodeCard), findsNothing);
    await tapKey(tester, 'frq-answer-B');
    await reveal(tester, find.byType(CodeCard));
    expect(find.text('Changed condition'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('a drawn answer appears only with the model answer', (
    tester,
  ) async {
    await _open(tester, '/free-response/frq-cart', examId: 'apphysics1');
    await tapKey(tester, 'frq-show-guide');
    expect(find.byType(FigureView), findsNothing);
    await tapKey(tester, 'frq-answer-A(ii)');
    await reveal(tester, find.byType(FigureView));
    expect(find.text('Distance as the area under the line'), findsOneWidget);
    await tapKey(tester, 'frq-answer-A(ii)');
    expect(find.byType(FigureView), findsNothing);
  });

  testWidgets('an exam without tasks shows no entry', (tester) async {
    await _open(tester, '/home', tasks: false);
    await reveal(tester, find.text('Practice Test'));
    expect(find.byKey(const Key('free-response-card')), findsNothing);
    await scrollThrough(tester);
    expect(find.text('Free response'), findsNothing);
    await openRoute(tester, '/free-response');
    expect(find.textContaining('no free-response tasks'), findsOneWidget);
    await openRoute(tester, '/free-response/dbq-mill-town');
    expect(find.text('This task is not available.'), findsOneWidget);
  });

  for (final scale in [1.5, 2.0]) {
    testWidgets('text scale $scale lays out without overflow', (tester) async {
      await _open(tester, '/free-response', textScale: scale);
      await scrollThrough(tester);
      for (final id in ['dbq-mill-town', 'saq-ten-hours', 'leq-canals']) {
        await openRoute(tester, '/free-response/$id');
        await scrollThrough(tester);
        if (id == 'dbq-mill-town') {
          await tester.tap(find.byKey(const Key('frq-clock')));
          await tester.pump(const Duration(minutes: 61));
          await reveal(tester, find.text('Open all'));
          await tester.tap(find.text('Open all'));
          await tester.pumpAndSettle();
          await scrollThrough(tester);
        }
        await tapKey(tester, 'frq-show-guide');
        await tapKey(tester, 'frq-answer-A');
        await scrollThrough(tester);
        await tester.tap(find.text('Save score'));
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull, reason: id);
        await _leave(tester);
      }
      await scrollThrough(tester);
      expect(tester.takeException(), isNull);
    }, skip: !kRealFontsAvailable);
  }

  for (final mode in [ThemeMode.light, ThemeMode.dark]) {
    testWidgets('accessibility guidelines, ${mode.name}', (tester) async {
      final handle = tester.ensureSemantics();
      Future<void> check() async {
        await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
        await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
        await expectLater(tester, meetsGuideline(textContrastGuideline));
      }

      await pumpPhone(
        tester,
        store: a11yStore(examId: 'apush', themeMode: mode),
        content: repositoryWithTasks(),
      );
      await reveal(tester, find.byKey(const Key('free-response-card')));
      await check();
      await openRoute(tester, '/free-response');
      await check();
      await openRoute(tester, '/free-response/dbq-mill-town');
      await check();
      await tapKey(tester, 'frq-source-0');
      await check();
      await tapKey(tester, 'frq-show-guide');
      await check();
      await tapKey(tester, 'frq-row-A.1');
      await check();
      handle.dispose();
    }, skip: !kRealFontsAvailable);
  }
}
