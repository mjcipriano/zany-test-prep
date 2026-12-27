import 'dart:async';
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/all_questions.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';
import 'package:zany_test_prep/domain/models/backup.dart';
import 'package:zany_test_prep/domain/models/profile.dart';
import 'package:zany_test_prep/domain/models/progress.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/adaptive_fixtures.dart';
import '../helpers/split_exam.dart';

// The app between the arrival of an exam's first file and of its practice
// bank. A spinner never settles, so the waiting page is pumped for a set time.

const _exam = 'apgov';
final _waiting = find.text('Getting the questions ready…');
final _retry = find.text('Try again');

/// Every way into questions beyond the lessons', and what shows it is in.
final _doors = {
  '/test': find.text('Full timed practice test'),
  '/practice/smart': find.byType(QuestionView),
  '/practice/unlocked': find.byType(QuestionView),
  '/practice/all': find.byType(QuestionView),
  '/survival': find.byType(QuestionView),
  '/diagnostic': find.byType(QuestionView),
};

ProviderContainer _container(WidgetTester tester) =>
    ProviderScope.containerOf(tester.element(find.byType(MaterialApp)));

Future<void> _push(WidgetTester tester, String route) async {
  unawaited(appRouter(tester).push(route));
  await tester.pump();
  await tester.pump(const Duration(seconds: 1));
}

List<Question> _bank(String exam) {
  final bundle = realBundle(exam);
  final inLessons = {for (final l in bundle.lessons) ...l.questionIds};
  return [
    for (final q in bundle.questions)
      if (!inLessons.contains(q.id)) q,
  ];
}

/// [_exam]'s returning student, with [change] made to their progress.
MemoryStore _store(void Function(AppProgress) change) {
  final store = a11yStore(examId: _exam);
  final progress = ProgressRepository(store).loadProgress();
  change(progress);
  store.setString('progress.v1', jsonEncode(progress.toJson()));
  return store;
}

void main() {
  testWidgets('Home and lessons do not wait for the practice bank', (
    tester,
  ) async {
    final desk = BankDesk()..held[_exam] = Completer();
    await pumpPhone(
      tester,
      store: a11yStore(examId: _exam),
      content: desk.repository,
    );
    expect(find.byKey(const Key('home-exam-switcher')), findsOneWidget);
    expect(desk.asked, [_exam]); // under way behind Home
    await openRoute(tester, '/lesson/${firstLessonId(tester)}');
    await startQuiz(tester);
    await answerAndCheck(tester);
    expect(find.text('Continue'), findsOneWidget);
    desk.held[_exam]!.complete(); // the lesson does not notice
    await tester.pumpAndSettle();
    expect(find.text('Continue'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  for (final MapEntry(key: route, value: open) in _doors.entries) {
    testWidgets('$route waits for the bank, and offers another try', (
      tester,
    ) async {
      final desk = BankDesk()
        ..held[_exam] = Completer()
        ..broken.add(_exam);
      await pumpPhone(
        tester,
        store: a11yStore(examId: _exam),
        content: desk.repository,
      );
      await _push(tester, route);
      expect(_waiting, findsOneWidget);
      expect(open, findsNothing);
      desk.held[_exam]!.complete();
      await tester.pumpAndSettle();
      expect(_retry, findsOneWidget);
      expect(open, findsNothing);

      desk.broken.clear();
      desk.held[_exam] = Completer();
      await tester.tap(_retry);
      await tester.pump();
      await tester.pump(const Duration(seconds: 1));
      expect(_waiting, findsOneWidget);
      desk.held[_exam]!.complete();
      await tester.pumpAndSettle();
      expect(open, findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  group('due reviews', () {
    AppProgress due(AppProgress progress, Iterable<String> ids) =>
        progress
          ..reviewQueue.addAll([
            for (final id in ids)
              ReviewItem(questionId: id, skillId: 'x', dueDay: '2026-01-01'),
          ]);
    Future<void> expectBadge(WidgetTester tester) async {
      final badge = find.bySemanticsLabel('Review, 2 due');
      await tester.scrollUntilVisible(badge, 200);
      expect(badge, findsOneWidget);
    }

    testWidgets('a question of the bank counts before the bank is in', (
      tester,
    ) async {
      final handle = tester.ensureSemantics();
      final desk = BankDesk()..held[_exam] = Completer();
      final lesson = realBundle(_exam).lessons.first.questionIds.first;
      await pumpPhone(
        tester,
        store: _store(
          // The third is of another exam and must not count here.
          (p) => due(p, [lesson, _bank(_exam).first.id, 'sat-math-x-q01']),
        ),
        content: desk.repository,
      );
      await expectBadge(tester);
      await _push(tester, '/review');
      expect(_waiting, findsOneWidget);
      desk.held[_exam]!.complete();
      await tester.pumpAndSettle();
      expect(find.byType(QuestionView), findsOneWidget);
      expect(find.text('1/2'), findsOneWidget);
      appRouter(tester).pop();
      await tester.pumpAndSettle();
      if (find.text('Leave').evaluate().isNotEmpty) {
        await tester.tap(find.text('Leave'));
        await tester.pumpAndSettle();
      }
      await expectBadge(tester); // the same as before
      handle.dispose();
    });

    testWidgets('questions of lessons are reviewed without waiting', (
      tester,
    ) async {
      final desk = BankDesk()..held[_exam] = Completer();
      final ids = realBundle(_exam).lessons.first.questionIds.take(2);
      await pumpPhone(
        tester,
        store: _store((p) => due(p, ids)),
        content: desk.repository,
      );
      await openRoute(tester, '/review');
      expect(find.byType(QuestionView), findsOneWidget);
      desk.held[_exam]!.complete();
      await tester.pumpAndSettle();
    });
  });

  testWidgets('progress shows no figures it would have to correct', (
    tester,
  ) async {
    final desk = BankDesk()..held[_exam] = Completer();
    await pumpPhone(
      tester,
      store: _store((p) {
        final lesson = realBundle(_exam).lessons.first.questionIds.first;
        for (final (id, correct) in [
          (lesson, 1),
          (_bank(_exam).first.id, 0),
          (_bank(_exam).last.id, 0),
        ]) {
          p.questionStats[id] = QuestionStat(
            questionId: id,
            attempts: 1,
            correct: correct,
          );
        }
      }),
      content: desk.repository,
    );
    await _push(tester, '/dashboard');
    expect(_waiting, findsOneWidget);
    desk.held[_exam]!.complete();
    await tester.pumpAndSettle();
    expect(find.text('33%'), findsWidgets); // one of three
  });

  testWidgets('progress with lessons only does not wait', (tester) async {
    final desk = BankDesk()..held[_exam] = Completer();
    await pumpPhone(
      tester,
      store: a11yStore(examId: _exam),
      content: desk.repository,
    );
    await openRoute(tester, '/dashboard');
    expect(find.text('Total XP'), findsOneWidget);
    desk.held[_exam]!.complete();
    await tester.pumpAndSettle();
  });

  testWidgets('switching exams while a bank loads', (tester) async {
    final desk = BankDesk()
      ..held[_exam] = Completer()
      ..held['apmicro'] = Completer();
    await pumpPhone(
      tester,
      store: a11yStore(examId: _exam),
      content: desk.repository,
    );
    final container = _container(tester);
    await container.read(appControllerProvider.notifier).switchExam('apmicro');
    await tester.pumpAndSettle();
    expect(desk.asked, [_exam, 'apmicro']);
    // Nothing holds on to the exam that was left.
    expect(container.exists(allQuestionsProvider(_exam)), isFalse);
    desk.held[_exam]!.complete(); // too late to matter
    await tester.pumpAndSettle();
    await _push(tester, '/practice/all');
    expect(_waiting, findsOneWidget);
    desk.held['apmicro']!.complete();
    await tester.pumpAndSettle();
    final shown = tester.widget<QuestionView>(find.byType(QuestionView));
    expect(shown.question.examId, 'apmicro');
    expect(tester.takeException(), isNull);
  });

  testWidgets('restoring a backup of another exam brings its bank', (
    tester,
  ) async {
    final desk = BankDesk();
    await pumpPhone(
      tester,
      store: a11yStore(examId: _exam),
      content: desk.repository,
    );
    final container = _container(tester);
    await container
        .read(appControllerProvider.notifier)
        .importBackup(
          BackupData(
            profile: UserProfile.initial('apmacro', 10),
            progress: AppProgress(),
            onboarded: true,
          ),
        );
    await tester.pumpAndSettle();
    expect(desk.asked, [_exam, 'apmacro']);
    expect(container.exists(allQuestionsProvider(_exam)), isFalse);
    final all = container.read(allQuestionsProvider('apmacro')).requireValue;
    expect(all.questions.length, realBundle('apmacro').questions.length);
  });
}
