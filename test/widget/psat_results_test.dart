import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/domain/services/scoring.dart';
import 'package:zany_test_prep/domain/services/timed_test.dart';
import 'package:zany_test_prep/features/test/test_result_views.dart';

/// The results page after a test with 600 in Reading and Writing and 500 in
/// Math, on a phone 360 points wide.
Future<void> _show(WidgetTester tester, ScoreScale scale) async {
  tester.view.physicalSize = const Size(360, 800);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  SectionResult section(String domain, int total, int score) => SectionResult(
    domain: domain,
    correct: 30,
    total: total,
    route: SectionRoute.harder,
    score: score,
  );
  await tester.pumpWidget(
    MaterialApp(
      home: TestResultsView(
        report: TimedTestReport(
          sections: [
            section('reading_writing', 54, 600),
            section('math', 44, 500),
          ],
          composite: 1100,
        ),
        scoring: ExamScoring(ScoringSpec(scale: scale)),
        compositeLabel: 'Estimated total score',
        adaptive: true,
        domainName: (d) => d,
        domainColor: (_) => Colors.blue,
        onDone: () {},
      ),
    ),
  );
}

void main() {
  testWidgets('the PSAT result gives the Selection Index and its caution', (
    tester,
  ) async {
    await _show(tester, ScoreScale.psat1520);
    // (2 x 600 + 500) / 10
    expect(
      find.text('National Merit Selection Index: about 170 (48 to 228)'),
      findsOneWidget,
    );
    expect(find.textContaining('varies from state to state'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('no other test of the suite mentions National Merit', (
    tester,
  ) async {
    for (final scale in [ScoreScale.sat1600, ScoreScale.psat1440]) {
      await _show(tester, scale);
      expect(find.textContaining('National Merit'), findsNothing);
    }
  });
}
