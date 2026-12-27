import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/free_response/task_sources.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import 'a11y_harness.dart' show answerAndCheck, startQuiz;
import 'free_response_fixtures.dart' show reveal, tapKey;

// What a student does, step by step, on the shipped content. The same steps
// run on an emulator (integration_test/) and in the headless widget tests
// (test/widget/device_flows_test.dart), so that a mistake in the steps is
// found without waiting for the emulator. Only finders and taps in here:
// nothing that needs a fake clock, a real plugin or a certain screen size.

/// Pumps until [finder] finds something, then lets the screen settle. On a
/// device an exam loads in another isolate, which takes real time.
Future<void> waitFor(WidgetTester tester, Finder finder) async {
  for (var i = 0; i < 900 && finder.evaluate().isEmpty; i++) {
    await tester.pump(const Duration(milliseconds: 100));
  }
  expect(finder, findsWidgets);
  await tester.pumpAndSettle();
}

final homeTitle = find.byKey(const Key('home-exam-switcher'));

ContentBundle _bundle(WidgetTester tester) => ProviderScope.containerOf(
  tester.element(find.byType(MaterialApp)),
).read(appControllerProvider).requireValue.bundle;

/// Taps through the welcome screens with the defaults (the SAT).
Future<void> onboardOnPhone(WidgetTester tester) async {
  await waitFor(tester, find.text('Welcome to Zany Test Prep'));
  for (var i = 0; i < 4; i++) {
    await tester.tap(find.text('Continue'));
    await tester.pumpAndSettle();
  }
  await tester.tap(find.text('Start learning'));
  await waitFor(tester, homeTitle);
}

/// Picks another exam from the list under the Home title.
Future<void> switchExamOnHome(WidgetTester tester, String examId) async {
  await tester.tap(homeTitle);
  await tester.pumpAndSettle();
  final option = find.byKey(Key('exam-option-$examId'));
  await tester.ensureVisible(option);
  await tester.pumpAndSettle();
  await tester.tap(option);
  await waitFor(tester, find.textContaining('Switched to'));
  expect(_bundle(tester).exam.id, examId);
}

/// From Home: opens the first lesson and plays it to its summary, answering
/// "A" (or "1") throughout.
Future<void> lessonFlow(WidgetTester tester) async {
  final bundle = _bundle(tester);
  final lesson = bundle.lessonsForDomain(bundle.domainIds.first).first;
  await tapKey(tester, 'lesson-${lesson.id}');
  await startQuiz(tester);
  for (var guard = 0; guard < 80; guard++) {
    if (find.text('Lesson complete!').evaluate().isNotEmpty) break;
    if (find.text('Check').evaluate().isNotEmpty) {
      await answerAndCheck(tester);
    } else {
      final last = find.text('Finish').evaluate().isNotEmpty;
      await tester.tap(find.text(last ? 'Finish' : 'Continue'));
      await tester.pumpAndSettle();
    }
  }
  expect(find.text('Lesson complete!'), findsOneWidget);
  expect(find.textContaining('XP'), findsWidgets);
  expect(tester.takeException(), isNull);
}

/// From Home: reads the documents of an essay task, writes, leaves, comes
/// back after [restart] (which starts the app again on the same storage),
/// marks the response with the scoring guide and saves the score.
Future<void> freeResponseFlow(
  WidgetTester tester, {
  required Future<void> Function() restart,
}) async {
  const answer = 'Labor was the argument, and not only prejudice.';
  final task = _bundle(tester).freeResponse.firstWhere(
    (t) => t.stimulus != null && TaskSources.isList(t.stimulus!),
  );
  final part = task.parts.first;
  final field = find.byKey(Key('frq-response-${part.label}'));

  Future<void> openTask() async {
    await tapKey(tester, 'free-response-card');
    await reveal(tester, find.byKey(Key('frq-task-${task.id}')));
    await tapKey(tester, 'frq-task-${task.id}');
  }

  await openTask();
  expect(find.text(task.title), findsOneWidget);

  // Every document opens in place, and again in the sheet over the page.
  for (var i = 0; i < task.stimulus!.parts.length; i++) {
    await tapKey(tester, 'frq-source-$i');
  }
  await tester.tap(find.text('Sources'));
  await tester.pumpAndSettle();
  expect(find.byKey(const Key('frq-sources-sheet')), findsOneWidget);
  await tester.tap(find.byTooltip('Back to the task'));
  await tester.pumpAndSettle();

  await reveal(tester, field);
  await tester.tap(field);
  await tester.pumpAndSettle();
  await tester.enterText(field, answer);
  final keyboard = await expectCaretAboveKeyboard(tester, field);
  if (keyboard > 0) debugPrint('KEYBOARD covers $keyboard points');

  await tester.pageBack();
  await tester.pumpAndSettle();
  await reveal(tester, find.text('In progress'));

  await restart();
  await waitFor(tester, homeTitle);
  await openTask();
  await reveal(tester, field);
  expect(find.text(answer), findsOneWidget);

  await tapKey(tester, 'frq-show-guide');
  await reveal(tester, find.text(answer)); // beside the guide
  final ticked = {part.mark(0), part.mark(1)};
  for (final mark in ticked) {
    await tapKey(tester, 'frq-row-$mark');
  }
  final earned = task.earned(ticked);
  expect(find.text('$earned of ${task.points} points'), findsOneWidget);
  await tapKey(tester, 'frq-answer-${part.label}');
  await tester.tap(find.byKey(const Key('frq-save')));
  await waitFor(
    tester,
    find.textContaining('Score saved: $earned of ${task.points}.'),
  );
  await tester.tap(find.text('Done'));
  await tester.pumpAndSettle();
  await reveal(tester, find.text('Best $earned of ${task.points}'));
  expect(find.text('In progress'), findsNothing);
  expect(tester.takeException(), isNull);
  await tester.pageBack();
  await tester.pumpAndSettle();
}

/// Checks that the line being typed in [field] is not behind the keyboard,
/// and returns how much of the screen the keyboard covers.
Future<double> expectCaretAboveKeyboard(
  WidgetTester tester,
  Finder field,
) async {
  // The keyboard slides in over a few frames of the phone's own.
  for (var i = 0; i < 10; i++) {
    await tester.pump(const Duration(milliseconds: 100));
  }
  await tester.pumpAndSettle();
  final text = tester
      .state<EditableTextState>(
        find.descendant(of: field, matching: find.byType(EditableText)),
      )
      .renderEditable;
  final caret = text.localToGlobal(
    text.getLocalRectForCaret(text.selection!.extent).bottomLeft,
  );
  final view = tester.view;
  final screen = view.physicalSize.height / view.devicePixelRatio;
  final keyboard = view.viewInsets.bottom / view.devicePixelRatio;
  expect(caret.dy, lessThanOrEqualTo(screen - keyboard));
  expect(caret.dy, greaterThan(kToolbarHeight));
  return keyboard;
}

/// From Home of an AP history: begins a practice test and goes on until a
/// source set has shown its source over each of its questions.
Future<void> historyTestFlow(WidgetTester tester) async {
  await reveal(tester, find.text('Practice Test'));
  await tester.tap(find.text('Practice Test'));
  await tester.pumpAndSettle();
  await reveal(tester, find.text('Begin test'));
  await tester.tap(find.text('Begin test'));
  await tester.pumpAndSettle();
  expect(find.text('Question 1 of 55'), findsOneWidget);

  Question shown() =>
      tester.widget<QuestionView>(find.byType(QuestionView)).question;
  String? set;
  var ofSet = 0;
  for (var i = 1; i < 55; i++) {
    final id = shown().passageSetId;
    if (set != null && id != set) break;
    if (id != null) {
      set = id;
      ofSet++;
      expect(find.byType(StimulusView), findsWidgets, reason: shown().id);
    }
    await tester.tap(find.text('Skip'));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull, reason: shown().id);
  }
  expect(ofSet, greaterThan(1), reason: 'a source with several questions');
}

/// Turns the daily reminder off and on again in Settings. Starts at Home with
/// the reminder on; [pending] counts the reminders the system holds. Turning
/// it on asks for the notification permission, so that half runs only when
/// [allowed] says there will be no question on the screen.
Future<void> reminderFlow(
  WidgetTester tester, {
  required Future<int> Function() pending,
  required bool allowed,
}) async {
  // Scheduling goes on after the switch has moved.
  Future<void> expectPending(Matcher matcher) async {
    var count = await pending();
    for (var i = 0; i < 100 && !matcher.matches(count, {}); i++) {
      await tester.pump(const Duration(milliseconds: 100));
      count = await pending();
    }
    expect(count, matcher);
  }

  await expectPending(greaterThan(0)); // planned when the app started
  await tester.tap(find.byIcon(Icons.settings_rounded));
  await tester.pumpAndSettle();
  final reminder = find.widgetWithText(SwitchListTile, 'Daily reminder');
  await reveal(tester, reminder);
  expect(find.textContaining('Every day at'), findsOneWidget);
  await tester.tap(reminder);
  await tester.pumpAndSettle();
  expect(find.textContaining('Every day at'), findsNothing);
  await expectPending(equals(0));
  if (!allowed) return;
  await tester.tap(reminder);
  await waitFor(tester, find.textContaining('Every day at'));
  await expectPending(greaterThan(0));
  await tester.tap(reminder);
  await tester.pumpAndSettle();
  await expectPending(equals(0));
}
