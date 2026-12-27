import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';
import 'package:zany_test_prep/domain/models/free_response_draft.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';

// A student's writing and score when things do not go in the usual order: the
// app is killed, the screen goes away by itself, the phone is slow.

const _exam = 'apush';
const _task = 'saq-ten-hours';
final _field = find.byKey(const Key('frq-response-A'));

/// A store that can hold back the writing of `progress.v1`, like a slow disk.
class _SlowStore extends MemoryStore {
  Completer<void>? hold;
  int progressWrites = 0;

  @override
  Future<void> setString(String key, String value) async {
    if (key == 'progress.v1') {
      progressWrites++;
      await hold?.future;
    }
    await super.setString(key, value);
  }
}

Future<_SlowStore> _open(WidgetTester tester, {String task = _task}) async {
  final store = _SlowStore();
  final seed = a11yStore(examId: _exam);
  for (final key in ['onboarded.v1', 'profile.v1', 'progress.v1']) {
    await store.setString(key, seed.getString(key)!);
  }
  store.progressWrites = 0;
  await pumpPhone(tester, store: store, content: repositoryWithTasks());
  await openRoute(tester, '/free-response');
  await tapKey(tester, 'frq-task-$task');
  return store;
}

FreeResponseDraft? _stored(MemoryStore store) =>
    ProgressRepository(store).loadDrafts().get(_exam, _task);

/// Android tells the app that it is going away; after this it may be killed
/// at any time. (The states back to resumed are only for the test binding,
/// which is shared; the screen does not store anything at those.)
Future<void> _background(WidgetTester tester) async {
  for (final state in [
    AppLifecycleState.inactive,
    AppLifecycleState.hidden,
    AppLifecycleState.paused,
    AppLifecycleState.hidden,
    AppLifecycleState.inactive,
    AppLifecycleState.resumed,
  ]) {
    tester.binding.handleAppLifecycleStateChanged(state);
  }
  await tester.idle();
}

/// The app dies without another word, and is opened again [away] later.
Future<void> _killAndReopen(
  WidgetTester tester,
  MemoryStore store, {
  Duration away = Duration.zero,
}) async {
  await tester.pumpWidget(const SizedBox());
  await tester.pump(away);
  await pumpPhone(tester, store: store, content: repositoryWithTasks());
}

void main() {
  setUpAll(() async {
    if (kRealFontsAvailable) await loadRealFonts();
  });

  testWidgets('typing without a pause is saved all the same', (tester) async {
    final store = await _open(tester);
    await reveal(tester, _field);
    var text = '';
    for (var i = 0; i < 10; i++) {
      text += 'word ';
      await tester.enterText(_field, text);
      await tester.pump(const Duration(milliseconds: 200));
    }
    final saved = _stored(store)?.responses['A'] ?? '';
    expect(saved.length, greaterThan(text.length ~/ 2));
  });

  testWidgets('a killed app comes back with the last word typed', (
    tester,
  ) async {
    final store = await _open(tester);
    await reveal(tester, _field);
    await tester.enterText(_field, 'Time belongs to the worker.');
    await _background(tester);
    expect(_stored(store)!.responses['A'], 'Time belongs to the worker.');
    await _killAndReopen(tester, store);
    await openRoute(tester, '/free-response');
    expect(find.text('In progress'), findsOneWidget);
    await tapKey(tester, 'frq-task-$_task');
    await reveal(tester, _field);
    expect(find.text('Time belongs to the worker.'), findsOneWidget);
  });

  testWidgets('the clock goes on when the app is killed on the desk', (
    tester,
  ) async {
    final store = await _open(tester);
    await tester.tap(find.byKey(const Key('frq-clock')));
    await tester.pump(const Duration(minutes: 1));
    await _background(tester);
    await _killAndReopen(tester, store, away: const Duration(minutes: 8));
    await openRoute(tester, '/free-response/$_task');
    expect(find.text('9:00 of 12 min'), findsOneWidget);
    await tester.pump(const Duration(minutes: 1)); // and it still runs
    expect(find.text('10:00 of 12 min'), findsOneWidget);

    // Leaving stops it, however long the student stays away.
    await tester.pageBack();
    await tester.pumpAndSettle();
    await _killAndReopen(tester, store, away: const Duration(minutes: 30));
    await openRoute(tester, '/free-response/$_task');
    expect(find.text('10:00 of 12 min'), findsOneWidget);
    await tester.pump(const Duration(minutes: 1));
    expect(find.text('10:00 of 12 min'), findsOneWidget);
  });

  testWidgets('a clock left running overnight stops where it was', (
    tester,
  ) async {
    final store = await _open(tester);
    await tester.tap(find.byKey(const Key('frq-clock')));
    await _background(tester); // in the first second
    await tester.pump(const Duration(minutes: 1));
    await _background(tester);
    await _killAndReopen(tester, store, away: const Duration(hours: 9));
    await openRoute(tester, '/free-response/$_task');
    expect(find.text('1:00 of 12 min'), findsOneWidget);
  });

  testWidgets('a screen replaced while typing still saves', (tester) async {
    final store = await _open(tester);
    await reveal(tester, _field);
    await tester.enterText(_field, 'Half a sent');
    appRouter(tester).go('/home'); // not a step back, so nothing is popped
    await tester.pumpAndSettle();
    expect(_stored(store)?.responses['A'], 'Half a sent');
    expect(tester.takeException(), isNull);
  });

  testWidgets('two quick taps on Save save once', (tester) async {
    final store = await _open(tester);
    await tapKey(tester, 'frq-show-guide');
    await tapKey(tester, 'frq-row-A.0');
    final save = find.byKey(const Key('frq-save'));
    await tester.tap(save);
    await tester.tap(save); // before the button has been redrawn
    await tester.pumpAndSettle();
    expect(store.progressWrites, 1);
    expect(find.text('Score saved: 1 of 3. +20 XP'), findsOneWidget);
    expect(find.text('Done'), findsOneWidget);
  });

  testWidgets('leaving while the score is being saved', (tester) async {
    final store = await _open(tester);
    await tapKey(tester, 'frq-show-guide');
    await tapKey(tester, 'frq-row-A.0');
    store.hold = Completer();
    await tester.tap(find.byKey(const Key('frq-save')));
    await tester.pump();
    await tester.pageBack();
    await tester.pumpAndSettle();
    store.hold!.complete();
    await tester.pumpAndSettle();
    expect(find.text('Best 1 of 3'), findsOneWidget);
    expect(find.text('Not scored yet'), findsNothing);
    expect(_stored(store)!.saved, isTrue);
    expect(tester.takeException(), isNull);
  });

  testWidgets('a row ticked during the save is not called saved', (
    tester,
  ) async {
    final store = await _open(tester);
    await tapKey(tester, 'frq-show-guide');
    await tapKey(tester, 'frq-row-A.0');
    store.hold = Completer();
    await tester.tap(find.byKey(const Key('frq-save')));
    await tester.pump();
    await tapKey(tester, 'frq-row-B.0');
    store.hold!.complete();
    await tester.pumpAndSettle();
    expect(find.text('2 of 3 points'), findsOneWidget);
    expect(find.text('Save score'), findsOneWidget);
    expect(_stored(store)!.saved, isFalse);
  });

  testWidgets('the line being typed stays above the keyboard', (tester) async {
    await _open(tester, task: 'dbq-mill-town');
    await reveal(tester, _field);
    await tester.showKeyboard(_field);
    const keyboard = 320.0;
    tester.view.viewInsets = const FakeViewPadding(bottom: keyboard);
    await tester.pumpAndSettle();
    var essay = '';
    for (var line = 1; line <= 40; line++) {
      essay += 'Line $line of the essay.\n';
      await tester.enterText(_field, essay);
      await tester.pumpAndSettle();
      final text = tester
          .state<EditableTextState>(
            find.descendant(of: _field, matching: find.byType(EditableText)),
          )
          .renderEditable;
      final caret = text.localToGlobal(
        text.getLocalRectForCaret(text.selection!.extent).bottomLeft,
      );
      expect(caret.dy, lessThanOrEqualTo(780 - keyboard), reason: '$line');
      expect(caret.dy, greaterThan(100), reason: '$line'); // under the bars
    }
  }, skip: !kRealFontsAvailable);
}
