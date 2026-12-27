import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/domain/models/reference_sheet.dart';
import 'package:zany_test_prep/features/home/home_screen.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';
import 'package:zany_test_prep/features/reference/formula_text.dart';
import 'package:zany_test_prep/features/reference/number_grid.dart';
import 'package:zany_test_prep/features/test/timed_test_screen.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';
import '../helpers/pump_app.dart';

final _button = find.byTooltip('Reference sheet');
final _sheet = find.byKey(const Key('reference-sheet'));
final _close = find.byTooltip('Close reference sheet');

ContentBundle _bundle(WidgetTester tester) => ProviderScope.containerOf(
  tester.element(find.byType(MaterialApp)),
).read(appControllerProvider).requireValue.bundle;

Future<void> _open(WidgetTester tester) async {
  await tester.tap(_button);
  await tester.pumpAndSettle();
  expect(_sheet, findsOneWidget);
}

Future<void> _pick(WidgetTester tester, String section) async {
  final chip = find.byKey(Key('reference-section-$section'));
  // A sheet with one section has no chips.
  if (chip.evaluate().isEmpty) return;
  await tester.ensureVisible(chip);
  await tester.pumpAndSettle();
  await tester.tap(chip);
  await tester.pumpAndSettle();
}

/// Opens a practice test with this plan over Home.
Future<void> _startTest(WidgetTester tester, TimedTestPlan plan) async {
  Navigator.of(
    tester.element(find.byType(HomeScreen)),
  ).push(MaterialPageRoute<void>(builder: (_) => TimedTestScreen(plan: plan)));
  await tester.pumpAndSettle();
  await tester.ensureVisible(find.text('Begin test'));
  await tester.pumpAndSettle();
  await tester.tap(find.text('Begin test'));
  await tester.pumpAndSettle();
}

TimedTestPlan _plan(List<(String, String)> modules) => TimedTestPlan(
  modules: [
    for (final (name, domain) in modules)
      TestModule(name: name, domain: domain, count: 3, minutes: 5),
  ],
);

void main() {
  setUpAll(() async {
    if (kRealFontsAvailable) await loadRealFonts();
  });

  group('from a lesson', () {
    testWidgets('opens over the question and keeps the picked answer', (
      tester,
    ) async {
      await pumpPhone(tester, store: a11yStore(examId: 'apchem'));
      await openRoute(tester, '/lesson/${firstLessonId(tester)}');
      await startQuiz(tester);
      await tester.tap(find.text('B'));
      await tester.pumpAndSettle();
      final before = tester.widget<QuestionView>(find.byType(QuestionView));
      expect(before.selectedChoiceId, 'B');

      await _open(tester);
      expect(find.text('Chemistry reference'), findsOneWidget);
      await tester.tap(find.bySemanticsLabel(RegExp('^Sodium, Na, ')));
      await tester.pumpAndSettle();
      expect(find.textContaining('Sodium (Na)'), findsOneWidget);
      expect(find.textContaining('mass 22.99'), findsOneWidget);
      await tester.tap(_close);
      await tester.pumpAndSettle();

      expect(_sheet, findsNothing);
      final after = tester.widget<QuestionView>(find.byType(QuestionView));
      expect(after.question.id, before.question.id);
      expect(after.selectedChoiceId, 'B');
    });

    testWidgets('the Back button closes the sheet, not the lesson', (
      tester,
    ) async {
      await pumpPhone(tester, store: a11yStore(examId: 'apstats'));
      await openRoute(tester, '/lesson/${firstLessonId(tester)}');
      await startQuiz(tester);
      await _open(tester);
      await tester.binding.handlePopRoute();
      await tester.pumpAndSettle();
      expect(_sheet, findsNothing);
      expect(find.text('Leave lesson?'), findsNothing);
      expect(find.byType(QuestionView), findsOneWidget);
    });

    testWidgets('comes back to the section last looked at', (tester) async {
      await pumpPhone(tester, store: a11yStore(examId: 'apstats'));
      await openRoute(tester, '/lesson/${firstLessonId(tester)}');
      await startQuiz(tester);
      await _open(tester);
      expect(find.text('Mean of a sample'), findsOneWidget);
      await _pick(tester, 't');
      expect(find.byType(NumberGrid), findsOneWidget);
      await tester.tap(_close);
      await tester.pumpAndSettle();
      await _open(tester);
      expect(find.byType(NumberGrid), findsOneWidget);
      expect(find.text('90%'), findsOneWidget);
    });

    testWidgets('the SAT has it in Math only', (tester) async {
      await pumpPhone(tester);
      final bundle = _bundle(tester);
      for (final (domain, found) in [
        ('reading_writing', findsNothing),
        ('math', findsOneWidget),
      ]) {
        final lesson = bundle.lessonsForDomain(domain).first.id;
        await openRoute(tester, '/lesson/$lesson');
        await startQuiz(tester);
        expect(find.byType(QuestionView), findsOneWidget);
        expect(_button, found, reason: domain);
        appRouter(tester).go('/home');
        await tester.pumpAndSettle();
      }
    });

    testWidgets('an exam that gives none has no button', (tester) async {
      for (final exam in ['act', 'apush', 'apcalcab']) {
        await pumpPhone(tester, store: a11yStore(examId: exam));
        expect(find.text('Reference sheet'), findsNothing, reason: exam);
        await openRoute(tester, '/lesson/${firstLessonId(tester)}');
        await startQuiz(tester);
        expect(find.byType(QuestionView), findsOneWidget);
        expect(_button, findsNothing, reason: exam);
        await tester.pumpWidget(const SizedBox.shrink());
      }
    });
  });

  group('in a practice test', () {
    testWidgets('the clock runs on and a typed answer stays', (tester) async {
      await pumpPhone(tester);
      await _startTest(tester, _plan([('Math', 'math')]));
      for (var i = 0; i < 2 && find.byType(TextField).evaluate().isEmpty; i++) {
        await tester.tap(find.text('Skip'));
        await tester.pumpAndSettle();
      }
      final typed = find.byType(TextField).evaluate().isNotEmpty;
      if (typed) {
        await tester.enterText(find.byType(TextField), '12');
      } else {
        await tapChoiceA(tester);
      }
      final question = tester
          .widget<QuestionView>(find.byType(QuestionView))
          .question
          .id;
      final clock = find.textContaining(RegExp(r'^0\d:\d\d$'));
      int left() {
        final parts = tester.widget<Text>(clock).data!.split(':');
        return int.parse(parts[0]) * 60 + int.parse(parts[1]);
      }

      await _open(tester);
      final before = left();
      await tester.pump(const Duration(seconds: 61));
      expect(_sheet, findsOneWidget);
      expect(left(), before - 61);
      // The time left is still in view above the sheet.
      expect(
        tester.getRect(clock).bottom,
        lessThan(tester.getRect(_sheet).top),
      );
      await tester.tap(_close);
      await tester.pumpAndSettle();

      final view = tester.widget<QuestionView>(find.byType(QuestionView));
      expect(view.question.id, question);
      if (typed) {
        expect(find.text('12'), findsWidgets);
      } else {
        expect(view.selectedChoiceId, 'A');
      }
    });

    testWidgets('the sheet closes when the time is up', (tester) async {
      await pumpPhone(tester);
      await _startTest(tester, _plan([('One', 'math'), ('Two', 'math')]));
      await _open(tester);
      await tester.pump(const Duration(minutes: 5, seconds: 1));
      await tester.pumpAndSettle();
      expect(_sheet, findsNothing);
      expect(find.text('Module complete'), findsOneWidget);
      expect(tester.takeException(), isNull);
    });

    testWidgets('time running out leaves the page without a sheet alone', (
      tester,
    ) async {
      await pumpPhone(tester);
      await _startTest(tester, _plan([('One', 'math'), ('Two', 'math')]));
      await tester.pump(const Duration(minutes: 5, seconds: 1));
      await tester.pumpAndSettle();
      expect(find.text('Module complete'), findsOneWidget);
    });

    testWidgets('is there in Math and not in Reading and Writing', (
      tester,
    ) async {
      await pumpPhone(tester);
      await _startTest(
        tester,
        _plan([('Words', 'reading_writing'), ('Math', 'math')]),
      );
      expect(_button, findsNothing);
      await tester.pump(const Duration(minutes: 5, seconds: 1));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Start next section'));
      await tester.pumpAndSettle();
      expect(_button, findsOneWidget);
    });

    testWidgets('the first page says what the real exam gives', (tester) async {
      for (final (exam, text) in [
        ('sat', 'you can open a reference sheet in Math'),
        ('apchem', 'you can open a reference sheet.'),
        ('act', 'The ACT gives no formula sheet.'),
        ('apes', 'you can open a reference sheet.'),
        ('apcalcab', 'The AP Calculus AB Exam gives no formula sheet.'),
      ]) {
        await pumpPhone(tester, store: a11yStore(examId: exam));
        await openRoute(tester, '/test');
        await tester.scrollUntilVisible(
          find.textContaining(text),
          200,
          scrollable: find.byType(Scrollable).first,
        );
        expect(find.textContaining(text), findsOneWidget, reason: exam);
        await tester.pumpWidget(const SizedBox.shrink());
      }
    });
  });

  testWidgets('from a free-response task, keeping what was typed', (
    tester,
  ) async {
    await pumpPhone(
      tester,
      store: a11yStore(examId: 'apphysics1'),
      content: repositoryWithTasks(),
    );
    await openRoute(tester, '/free-response/frq-cart');
    final field = find.byKey(const Key('frq-response-A(i)'));
    await reveal(tester, field);
    await tester.enterText(field, 'The slope is the acceleration.');
    final page = tester
        .state<ScrollableState>(find.byType(Scrollable).first)
        .position;
    final place = page.pixels;
    expect(place, greaterThan(0));
    await _open(tester);
    await _pick(tester, 'motion');
    expect(find.text('Newton’s second law'), findsOneWidget);
    await tester.tap(_close);
    await tester.pumpAndSettle();
    expect(page.pixels, place);
    expect(find.text('The slope is the acceleration.'), findsOneWidget);
  });

  testWidgets('from Home', (tester) async {
    await pumpPhone(tester, store: a11yStore(examId: 'apcsp'));
    await tester.scrollUntilVisible(
      find.text('Reference sheet'),
      200,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Reference sheet'));
    await tester.pumpAndSettle();
    expect(find.text('Pseudocode reference'), findsNothing);
    expect(find.text('DISPLAY(expression)'), findsOneWidget);
    await tester.pageBack();
    await tester.pumpAndSettle();
    expect(find.byType(HomeScreen), findsOneWidget);
  });

  group('a table of numbers', () {
    testWidgets('keeps its headings beside and above the numbers', (
      tester,
    ) async {
      final handle = tester.ensureSemantics();
      await pumpPhone(tester, store: a11yStore(examId: 'apstats'));
      await openRoute(tester, '/reference');
      await _pick(tester, 'z');
      final grid = find.byType(NumberGrid);
      await tester.drag(grid, const Offset(0, -1650));
      await tester.pumpAndSettle();
      await tester.drag(grid, const Offset(-220, 0));
      await tester.pumpAndSettle();
      // z = 1.96: row 1.9, column .06, area .9750.
      final row = tester.getCenter(find.text('1.9'));
      final column = tester.getCenter(find.text('.06'));
      final cell = find.text('.9750');
      expect(cell, findsOneWidget);
      expect(tester.getCenter(cell).dy, moreOrLessEquals(row.dy, epsilon: 1));
      expect(
        tester.getCenter(cell).dx,
        moreOrLessEquals(column.dx, epsilon: 1),
      );
      expect(find.bySemanticsLabel('z 1.9, column .06: .9750'), findsOneWidget);
      await tester.tap(cell);
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
      handle.dispose();
    });
  });

  testWidgets('a formula is read out in words', (tester) async {
    final handle = tester.ensureSemantics();
    await pumpPhone(tester, store: a11yStore(examId: 'apstats'));
    await openRoute(tester, '/reference');
    expect(
      find.bySemanticsLabel(
        RegExp(r'^Mean of a sample\s+x bar equals 1 over n, the sum of'),
      ),
      findsOneWidget,
    );
    await tester.scrollUntilVisible(
      find.text('each value in turn'),
      200,
      scrollable: find.byType(Scrollable).last,
    );
    await tester.pumpAndSettle();
    expect(
      find.bySemanticsLabel('x sub i: each value in turn'),
      findsOneWidget,
    );
    handle.dispose();
  });

  testWidgets('keyboard answers are shown as they are typed', (tester) async {
    final handle = tester.ensureSemantics();
    await pumpPhone(tester, store: a11yStore(examId: 'apes'));
    await openRoute(tester, '/reference');
    // The first is the subscript, drawn; the second is what to type.
    expect(find.text('NO_3'), findsOneWidget);
    expect(find.bySemanticsLabel('N O sub 3: type NO_3'), findsOneWidget);
    expect(find.textContaining('only in Bluebook'), findsOneWidget);
    handle.dispose();
  });

  group('every section', () {
    const exams = [
      'sat', 'apstats', 'apphysics1', 'apchem', 'apbio', 'apes', 'apcsp', //
    ];

    Future<void> each(
      WidgetTester tester,
      String exam,
      Future<void> Function(ReferenceSection section) check,
    ) async {
      final repo = testReferenceRepository();
      final id = (await repo.index())[exam]!.sheetId!;
      for (final section in (await repo.sheet(id)).sections) {
        await _pick(tester, section.id);
        await check(section);
      }
    }

    for (final scale in kA11yTextScales) {
      for (final exam in exams) {
        testWidgets(
          '$exam lays out at text scale $scale',
          skip: !kRealFontsAvailable,
          (tester) async {
            await pumpPhone(
              tester,
              store: a11yStore(examId: exam),
              textScale: scale,
            );
            await openRoute(tester, '/reference');
            await each(tester, exam, (section) async {
              // Every formula, scrolled into being and measured.
              final list = tester
                  .stateList<ScrollableState>(find.byType(Scrollable))
                  .where((s) => s.position.axis == Axis.vertical)
                  .last
                  .position;
              final end = section.items.any((i) => i is GridItem)
                  ? 0
                  : list.maxScrollExtent;
              for (var y = 0.0; y <= end + 500; y += 500) {
                list.jumpTo(y.clamp(0, list.maxScrollExtent));
                await tester.pump();
                expect(tester.takeException(), isNull, reason: section.id);
                for (final f in tester.renderObjectList<RenderFormula>(
                  find.byElementPredicate(
                    (e) => e.renderObject is RenderFormula,
                  ),
                )) {
                  expect(f.overflows, isFalse, reason: section.id);
                  if (scale == 1) expect(f.shrunk, isFalse);
                }
              }
            });
          },
        );
      }
    }

    for (final mode in [ThemeMode.light, ThemeMode.dark]) {
      for (final exam in exams) {
        testWidgets(
          '$exam meets the guidelines, ${mode.name}',
          skip: !kRealFontsAvailable,
          (tester) async {
            final handle = tester.ensureSemantics();
            await pumpPhone(
              tester,
              store: a11yStore(examId: exam, themeMode: mode),
            );
            await openRoute(tester, '/reference');
            await each(tester, exam, (section) async {
              await expectLater(
                tester,
                meetsGuideline(androidTapTargetGuideline),
              );
              await expectLater(
                tester,
                meetsGuideline(labeledTapTargetGuideline),
              );
              await expectLater(tester, meetsGuideline(textContrastGuideline));
            });
            handle.dispose();
          },
        );
      }
    }
  });
}
