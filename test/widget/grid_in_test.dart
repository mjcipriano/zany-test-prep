import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/core/sound_service.dart';
import 'package:zany_test_prep/domain/models/difficulty.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/domain/services/game_service.dart';
import 'package:zany_test_prep/features/lessons/lesson_player.dart';

Question _spr() => const Question(
  id: 'spr1',
  examId: 'sat',
  domain: 'math',
  section: 'algebra',
  skill: 'linear_equations',
  lessonId: 'l1',
  difficulty: Difficulty.easy,
  type: QuestionType.studentProduced,
  estimatedTimeSeconds: 70,
  prompt: 'If 3x = 36, what is x?',
  explanation: 'Divide both sides by 3: x = 12.',
  tags: ['algebra'],
  answer: ProducedAnswer(
    type: 'numeric',
    value: 12,
    accepted: ['12'],
    mistakes: [CommonMistake(value: 33, note: 'Divide; do not subtract.')],
  ),
);

Future<void> _open(WidgetTester tester) async {
  await tester.pumpWidget(
    ProviderScope(
      overrides: [soundServiceProvider.overrideWithValue(NoopSoundService())],
      child: MaterialApp(
        home: LessonPlayer(
          title: 'Test',
          questions: [_spr()],
          onComplete: (results) async => throw UnimplementedError(),
        ),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('grid-in: Check enables after typing and accepts the answer', (
    tester,
  ) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [soundServiceProvider.overrideWithValue(NoopSoundService())],
        child: MaterialApp(
          home: LessonPlayer(
            title: 'Test',
            questions: [_spr()],
            onComplete: (results) async => const LessonOutcome(
              xpGained: 0,
              correct: 1,
              total: 1,
              stars: 3,
              leveledUp: false,
              oldLevel: 1,
              newLevel: 1,
              currentStreak: 1,
              streakExtended: true,
              streakReset: false,
              dailyGoalMet: false,
              dailyGoalJustMet: false,
              newBadges: [],
            ),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    // Before typing, Check is disabled (tapping does nothing → no feedback).
    await tester.tap(find.text('Check'));
    await tester.pumpAndSettle();
    expect(find.text('Correct!'), findsNothing);

    // Type the answer; Check should now work and accept it.
    await tester.enterText(find.byType(TextField), '12');
    await tester.pumpAndSettle();
    await tester.tap(find.text('Check'));
    await tester.pumpAndSettle();
    expect(find.text('Correct!'), findsOneWidget);
  });

  testWidgets('grid-in: a mixed number is explained, not marked wrong', (
    tester,
  ) async {
    await _open(tester);
    await tester.enterText(find.byType(TextField), '3 1/2');
    await tester.pumpAndSettle();
    expect(find.textContaining('Type 7/2 or 3.5'), findsOneWidget);
    await tester.tap(find.text('Check'));
    await tester.pumpAndSettle();
    expect(find.text('Not quite'), findsNothing);
  });

  testWidgets('grid-in: a common mistake gets its own note', (tester) async {
    await _open(tester);
    await tester.enterText(find.byType(TextField), '33');
    await tester.pumpAndSettle();
    await tester.tap(find.text('Check'));
    await tester.pumpAndSettle();
    expect(find.text('Not quite'), findsOneWidget);
    expect(find.text('Divide; do not subtract.'), findsOneWidget);
    expect(find.text('Answer: 12'), findsOneWidget);
  });

  testWidgets('grid-in: the minus and slash keys type into the field', (
    tester,
  ) async {
    await _open(tester);
    await tester.tap(find.bySemanticsLabel('Minus sign'));
    await tester.enterText(
      find.byType(TextField),
      '${tester.widget<TextField>(find.byType(TextField)).controller!.text}3',
    );
    await tester.tap(find.bySemanticsLabel('Fraction slash'));
    await tester.pumpAndSettle();
    expect(
      tester.widget<TextField>(find.byType(TextField)).controller!.text,
      '−3/',
    );
  });
}
