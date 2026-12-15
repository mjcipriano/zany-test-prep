import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../helpers/pump_app.dart';

/// The Home title is the exam switcher: tapping it drops down the grouped
/// exam list, and picking an exam loads it without a trip to Settings.
void main() {
  const switcher = Key('home-exam-switcher');

  testWidgets('tapping the title lists the exams and switches to the SAT', (
    tester,
  ) async {
    final store = await pumpApp(tester);
    await onboardWithExam(tester, 'ACT');
    expect(find.text('ENGLISH'), findsOneWidget);

    await tester.tap(find.byKey(switcher));
    await tester.pumpAndSettle();
    expect(find.text('College admission'), findsOneWidget);
    expect(find.text('AP Math & Science'), findsOneWidget);
    expect(find.byKey(const Key('exam-option-act')), findsOneWidget);

    await tester.tap(find.byKey(const Key('exam-option-sat')));
    await tester.pumpAndSettle();

    expect(find.text('Switched to the SAT.'), findsOneWidget);
    final profile = jsonDecode(store.getString('profile.v1')!) as Map;
    expect(profile['examId'], 'sat');
    expect(find.text('READING & WRITING'), findsOneWidget);
    expect(find.text('ENGLISH'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('an exam further down the list can be scrolled to and picked', (
    tester,
  ) async {
    final store = await pumpApp(tester);
    await onboardWithExam(tester, 'SAT');

    await tester.tap(find.byKey(switcher));
    await tester.pumpAndSettle();
    final option = find.byKey(const Key('exam-option-apcalcab'));
    await tester.ensureVisible(option);
    await tester.pumpAndSettle();
    await tester.tap(option);
    await tester.pumpAndSettle();

    expect(find.text('Switched to the AP Calc AB exam.'), findsOneWidget);
    final profile = jsonDecode(store.getString('profile.v1')!) as Map;
    expect(profile['examId'], 'apcalcab');
    expect(find.text('READING & WRITING'), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets(
    'picking the current exam or dismissing the list changes nothing',
    (tester) async {
      final store = await pumpApp(tester);
      await onboardWithExam(tester, 'SAT');

      await tester.tap(find.byKey(switcher));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('exam-option-sat')));
      await tester.pumpAndSettle();
      expect(find.textContaining('Switched to'), findsNothing);

      await tester.tap(find.byKey(switcher));
      await tester.pumpAndSettle();
      await tester.tapAt(const Offset(990, 3190)); // outside the menu
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('exam-option-act')), findsNothing);
      final profile = jsonDecode(store.getString('profile.v1')!) as Map;
      expect(profile['examId'], 'sat');
      expect(find.text('READING & WRITING'), findsOneWidget);
    },
  );

  testWidgets('with a single shipped exam the title is not a switcher', (
    tester,
  ) async {
    await pumpApp(tester, examsJson: '{"enabled": ["sat"]}');
    await onboardWithExam(tester, 'SAT');
    expect(find.text('Zany Test Prep'), findsOneWidget);
    expect(find.byKey(switcher), findsNothing);
    expect(find.byTooltip('Switch exam'), findsNothing);
  });
}
