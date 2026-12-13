import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../helpers/pump_app.dart';

/// End-to-end AP coverage: the exam picker offers the AP courses, choosing one
/// loads its bundle, the path is laid out by unit, a lesson plays, and the
/// practice test follows the course's two-part multiple-choice section.
void main() {
  testWidgets('onboarding offers AP courses and home shows the units', (
    tester,
  ) async {
    final store = await pumpApp(tester);
    await onboardWithExam(tester, 'AP Calc AB');

    expect(find.text('AP Calc AB'), findsOneWidget); // under the app title
    expect(find.text('CALCULUS AB'), findsOneWidget);
    expect(find.text('Unit 1 · Limits & Continuity'), findsOneWidget);
    // Unit 1 is four topics long, so the next unit starts below the fold.
    await tester.scrollUntilVisible(
      find.text('Unit 2 · Differentiation: Definition & Rules'),
      300,
      scrollable: find.byType(Scrollable).first,
    );
    expect(
      find.text('Unit 2 · Differentiation: Definition & Rules'),
      findsOneWidget,
    );
    expect(find.text('READING & WRITING'), findsNothing);

    final profile = jsonDecode(store.getString('profile.v1')!) as Map;
    expect(profile['examId'], 'apcalcab');
  });

  testWidgets('an AP lesson plays from its mini-lesson to a question', (
    tester,
  ) async {
    await pumpApp(tester);
    await onboardWithExam(tester, 'AP Precalc');

    await tester.tap(
      find.byKey(
        const ValueKey('lesson-apprecalc-precalc-rates-of-change-easy'),
      ),
    );
    await tester.pumpAndSettle();
    for (var guard = 0; guard < 6; guard++) {
      if (find.text('Start').evaluate().isNotEmpty) break;
      await tester.tap(find.text('Next'));
      await tester.pumpAndSettle();
    }
    await tester.tap(find.text('Start'));
    await tester.pumpAndSettle();
    expect(find.text('Check'), findsOneWidget);
    expect(find.text('1/12'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('the AP practice test mirrors the two-part section', (
    tester,
  ) async {
    await pumpApp(tester);
    await onboardWithExam(tester, 'AP Calc BC');

    await tester.tap(find.text('Practice Test'));
    await tester.pumpAndSettle();
    expect(find.text('AP Calc BC Practice Test'), findsOneWidget);
    expect(find.text('29 q · 62 min'), findsOneWidget);
    expect(find.text('13 q · 38 min'), findsOneWidget);
    expect(find.textContaining('Total: 42 questions'), findsOneWidget);

    await tester.tap(find.text('Begin test'));
    await tester.pumpAndSettle();
    expect(find.text('Question 1 of 29'), findsOneWidget);
  });

  testWidgets('a single-section AP test shows one part and a source question', (
    tester,
  ) async {
    await pumpApp(tester);
    await onboardWithExam(tester, 'APUSH');

    expect(find.text('Period 1 · 1491–1607'), findsOneWidget);
    await tester.tap(find.text('Practice Test'));
    await tester.pumpAndSettle();
    expect(find.text('APUSH Practice Test'), findsOneWidget);
    expect(find.text('55 q · 55 min'), findsOneWidget);
    await tester.tap(find.text('Begin test'));
    await tester.pumpAndSettle();
    expect(find.text('Question 1 of 55'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('the exam picker groups exams under headings', (tester) async {
    await pumpApp(tester);
    await tester.tap(find.text('Continue')); // welcome -> offline
    await tester.pumpAndSettle();
    await tester.tap(find.text('Continue')); // offline -> exam
    await tester.pumpAndSettle();
    expect(find.text('Choose your exam'), findsOneWidget);
    expect(find.text('College admission'), findsOneWidget);
    for (final heading in [
      'AP Math & Science',
      'AP History & Social Science',
    ]) {
      await tester.scrollUntilVisible(
        find.text(heading),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      expect(find.text(heading), findsOneWidget);
    }
    // choosing an exam far down the list still works
    await tester.ensureVisible(find.text('AP Psych'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('AP Psych'));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
  });

  testWidgets('settings can switch from the SAT to an AP course', (
    tester,
  ) async {
    final store = await pumpApp(tester);
    await onboardDefault(tester);

    await tester.tap(find.byIcon(Icons.settings_rounded));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Exam'));
    await tester.pumpAndSettle();
    // the dialog lists the exams under their group headings
    expect(find.text('College admission'), findsOneWidget);
    expect(find.text('AP Math & Science'), findsOneWidget);
    await tester.ensureVisible(find.text('AP Calc AB'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('AP Calc AB'));
    await tester.pumpAndSettle();

    expect(find.text('Switched to the AP Calc AB exam.'), findsOneWidget);
    final profile = jsonDecode(store.getString('profile.v1')!) as Map;
    expect(profile['examId'], 'apcalcab');
  });
}
