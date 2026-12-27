import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/features/home/home_screen.dart';
import 'package:zany_test_prep/features/test/timed_test_screen.dart';

import '../helpers/a11y_harness.dart';

// A practice test in progress is an hour of work: the way out asks first.

const _plan = TimedTestPlan(
  modules: [
    TestModule(name: 'Part A', domain: 'us_government', count: 3, minutes: 5),
    TestModule(name: 'Part B', domain: 'us_government', count: 3, minutes: 5),
  ],
);

final _question = find.text('Leave this test?');
final _home = find.byKey(const Key('home-exam-switcher'));

/// Opens a short AP Government test and answers its first question.
Future<void> _begin(WidgetTester tester) async {
  await pumpPhone(tester, store: a11yStore(examId: 'apgov'));
  Navigator.of(tester.element(find.byType(HomeScreen))).push(
    MaterialPageRoute<void>(builder: (_) => const TimedTestScreen(plan: _plan)),
  );
  await tester.pumpAndSettle();
  await tester.ensureVisible(find.text('Begin test'));
  await tester.tap(find.text('Begin test'));
  await tester.pumpAndSettle();
  await tapChoiceA(tester);
  expect(find.text('Next'), findsOneWidget);
}

/// The system back button or gesture.
Future<void> _back(WidgetTester tester) async {
  await tester.binding.handlePopRoute();
  await tester.pumpAndSettle();
}

Future<void> _submit(WidgetTester tester) async {
  await tester.tap(find.text('Review'));
  await tester.pumpAndSettle();
  await tester.tap(find.text('Submit section'));
  await tester.pumpAndSettle();
  await tester.tap(find.text('Submit'));
  await tester.pumpAndSettle();
}

void main() {
  setUpAll(() async {
    if (kRealFontsAvailable) await loadRealFonts();
  });

  testWidgets('back during a section asks, and keeps the answers', (
    tester,
  ) async {
    await _begin(tester);
    await _back(tester);
    expect(_question, findsOneWidget);
    // The clock goes on behind the question.
    await tester.pump(const Duration(seconds: 30));
    await tester.tap(find.text('Keep going'));
    await tester.pumpAndSettle();
    expect(find.text('Question 1 of 3'), findsOneWidget);
    expect(find.text('Next'), findsOneWidget); // still answered
    final left = tester.widget<Text>(
      find.textContaining(RegExp(r'^\d\d:\d\d$')),
    );
    expect(left.data!.compareTo('04:30'), lessThanOrEqualTo(0));

    // A second back closes the question; it does not leave.
    await _back(tester);
    await _back(tester);
    expect(_question, findsNothing);
    expect(find.text('Question 1 of 3'), findsOneWidget);
  });

  testWidgets('leaving is possible, and the clock dies with the test', (
    tester,
  ) async {
    await _begin(tester);
    // One second before the end, so that the clock would run out while the
    // page slides away.
    await tester.pump(const Duration(minutes: 4, seconds: 59));
    await _back(tester);
    await tester.tap(find.text('Leave and lose it'));
    await tester.pump();
    await tester.pump(const Duration(seconds: 2));
    await tester.pumpAndSettle();
    expect(_home, findsOneWidget);
    expect(find.text('Section complete'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('time running out closes the question and ends the section', (
    tester,
  ) async {
    await _begin(tester);
    await _back(tester);
    await tester.pump(const Duration(minutes: 5));
    await tester.pumpAndSettle();
    expect(_question, findsNothing);
    expect(find.text('Module complete'), findsOneWidget);
    await tester.tap(find.text('Start next module'));
    await tester.pumpAndSettle();
    expect(find.text('Question 1 of 3'), findsOneWidget);
    expect(find.text('05:00'), findsOneWidget);

    // The last section ends in the results, with nothing left over them.
    await _back(tester);
    await tester.pump(const Duration(minutes: 5));
    await tester.pumpAndSettle();
    expect(_question, findsNothing);
    expect(find.text('Test results'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('time running out closes the submit question and the list', (
    tester,
  ) async {
    await _begin(tester);
    await tester.tap(find.text('Review'));
    await tester.pumpAndSettle();
    await tester.pump(const Duration(minutes: 5));
    await tester.pumpAndSettle();
    expect(find.text('Jump to a question'), findsNothing);
    await tester.tap(find.text('Start next module'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Review'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Submit section'));
    await tester.pumpAndSettle();
    await tester.pump(const Duration(minutes: 5));
    await tester.pumpAndSettle();
    expect(find.text('Submit this section?'), findsNothing);
    expect(find.text('Test results'), findsOneWidget);
  });

  testWidgets('between sections it asks; before and after the test not', (
    tester,
  ) async {
    await _begin(tester);
    await _submit(tester);
    expect(find.text('Module complete'), findsOneWidget);
    await _back(tester);
    expect(_question, findsOneWidget);
    await tester.tap(find.text('Keep going'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Start next module'));
    await tester.pumpAndSettle();
    await _submit(tester);
    expect(find.text('Test results'), findsOneWidget);
    await _back(tester);
    expect(_home, findsOneWidget);

    await openRoute(tester, '/test');
    expect(find.text('Full timed practice test'), findsOneWidget);
    await _back(tester);
    expect(_question, findsNothing);
    expect(_home, findsOneWidget);
  });

  testWidgets('the question fits at double text size', (tester) async {
    await pumpPhone(tester, store: a11yStore(examId: 'apgov'), textScale: 2);
    await beginTimedTest(tester);
    await _back(tester);
    expect(_question, findsOneWidget);
    expect(find.text('Keep going').hitTestable(), findsOneWidget);
    expect(find.text('Leave and lose it').hitTestable(), findsOneWidget);
    expect(tester.takeException(), isNull);
  }, skip: !kRealFontsAvailable);
}
