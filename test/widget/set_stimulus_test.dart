import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

/// An ACT Science passage: an introduction and two tables under one title.
Question _question() => Question.fromJson({
  'question_id': 'q1',
  'exam_id': 'act',
  'domain': 'science',
  'section': 's',
  'skill': 'data_representation',
  'lesson_id': 'l',
  'difficulty': 'medium',
  'question_type': 'data_interpretation',
  'estimated_time_seconds': 60,
  'prompt': 'According to Table 2, what was the period at 0.50 m?',
  'explanation': 'e',
  'stimulus': {
    'type': 'set',
    'title': 'The Period of a Pendulum',
    'parts': [
      {'type': 'passage', 'title': 'Introduction', 'text': 'Intro text.'},
      {
        'type': 'table',
        'table': {
          'caption': 'Table 1. Results of Experiment 1',
          'headers': ['Mass (g)', 'Period (s)'],
          'rows': [
            ['50', '2.01'],
            ['100', '2.02'],
          ],
        },
      },
      {
        'type': 'table',
        'table': {
          'caption': 'Table 2. Results of Experiment 2',
          'headers': ['Length (m)', 'Period (s)'],
          'rows': [
            ['0.25', '1.00'],
            ['0.50', '1.42'],
          ],
        },
      },
    ],
  },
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
  test('a set stimulus keeps its parts in order', () {
    final s = _question().stimulus!;
    expect(s.isSet, isTrue);
    expect(s.isLongPassage, isFalse);
    final types = [for (final p in s.parts) p.type];
    expect(types, ['passage', 'table', 'table']);
    expect(s.parts[1].table!.caption, 'Table 1. Results of Experiment 1');
  });

  testWidgets('a set shows its introduction and tables', (tester) async {
    await _pump(tester, _question());
    expect(find.text('Introduction'), findsOneWidget);
    expect(find.text('Intro text.'), findsOneWidget);
    expect(find.text('Table 1. Results of Experiment 1'), findsOneWidget);
    expect(find.text('Table 2. Results of Experiment 2'), findsOneWidget);
    expect(find.byType(DataTable), findsNWidgets(2));
    expect(find.text('1.42'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
