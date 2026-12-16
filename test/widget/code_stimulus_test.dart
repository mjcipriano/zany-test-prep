import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

const _program =
    'total ← 0\nREPEAT 3 TIMES\n{\n   total ← total + 4\n}\nDISPLAY(total)';

Question _question(String code) => Question.fromJson({
  'question_id': 'q1',
  'exam_id': 'apcsp',
  'domain': 'computer_science',
  'section': 's',
  'skill': 'csp_control',
  'lesson_id': 'l',
  'difficulty': 'easy',
  'question_type': 'multiple_choice',
  'estimated_time_seconds': 75,
  'prompt': 'What is displayed when the program runs?',
  'explanation': 'e',
  'stimulus': {'type': 'code', 'title': 'Program', 'text': code},
  'choices': [
    for (final id in ['A', 'B', 'C', 'D'])
      {'id': id, 'text': 'Option $id', 'rationale': 'r'},
  ],
  'correct_choice': 'B',
});

Future<void> _pump(WidgetTester tester, Question q) async {
  tester.view.physicalSize = const Size(360, 780);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.reset);
  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: QuestionView(
          question: q,
          answered: false,
          selectedChoiceId: null,
          textController: TextEditingController(),
          onSelectChoice: (_) {},
        ),
      ),
    ),
  );
  await tester.pump();
}

void main() {
  test('a code stimulus is recognised', () {
    final q = _question(_program);
    expect(q.stimulus!.isCode, isTrue);
    expect(q.stimulus!.isLongPassage, isFalse);
  });

  testWidgets('a program keeps its lines and uses a fixed-width font', (
    tester,
  ) async {
    await _pump(tester, _question(_program));
    expect(find.byType(CodeCard), findsOneWidget);
    final listing = tester.widget<Text>(find.text(_program));
    expect(listing.softWrap, isFalse);
    expect(listing.style!.fontFamily, 'JetBrains Mono');
    expect(find.text('Program'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('a long line scrolls sideways instead of overflowing', (
    tester,
  ) async {
    final wide =
        'IF ((score ≥ passingScore) AND (attempts < maximumAttempts) AND (NOT finished))\n{\n   DISPLAY("ok")\n}';
    await _pump(tester, _question(wide));
    expect(tester.takeException(), isNull);
    final scroll = find.descendant(
      of: find.byType(CodeCard),
      matching: find.byType(SingleChildScrollView),
    );
    expect(scroll, findsOneWidget);
    expect(
      tester.getSize(find.text(wide)).width,
      greaterThan(tester.getSize(scroll).width),
    );
  });
}
