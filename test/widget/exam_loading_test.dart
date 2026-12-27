import 'dart:async';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/app.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/data/repositories/content_repository.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';
import '../helpers/pump_app.dart';

// What the app shows while a big bundle loads in the background. The spinner
// never settles, so these tests pump for a set time.

/// The real content, with the bundle of [slowExam] held back until [arrive]
/// completes.
ContentRepository _slow(String slowExam, Completer<void> arrive) =>
    ContentRepository(
      reader: (path) async {
        if (path.endsWith('/$slowExam.bundle.json')) await arrive.future;
        return File(path).readAsStringSync();
      },
    );

void main() {
  testWidgets('the splash shows until the first exam is in', (tester) async {
    final arrive = Completer<void>();
    await tester.pumpWidget(
      ProviderScope(
        overrides: testOverrides(
          a11yStore(examId: 'apgov'),
          content: _slow('apgov', arrive),
        ),
        child: const ZanyTestPrepApp(),
      ),
    );
    await tester.pump(const Duration(seconds: 2));
    expect(find.byType(LinearProgressIndicator), findsOneWidget);
    expect(find.byKey(const Key('home-exam-switcher')), findsNothing);
    arrive.complete();
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('home-exam-switcher')), findsOneWidget);
  });

  testWidgets('a slow exam switch says so, blocks taps and keeps changes', (
    tester,
  ) async {
    final arrive = Completer<void>();
    final store = a11yStore(examId: 'apgov');
    await pumpPhone(tester, store: store, content: _slow('apush', arrive));
    await tester.tap(find.byKey(const Key('home-exam-switcher')));
    await tester.pumpAndSettle();
    final option = find.byKey(const Key('exam-option-apush'));
    await tester.ensureVisible(option);
    await tester.pumpAndSettle();
    await tester.tap(option);
    await tester.pump();
    await tester.pump(const Duration(seconds: 1));
    expect(find.text('Loading APUSH…'), findsOneWidget);

    // Nothing of the exam being left can be opened.
    await tester.tapAt(tester.getCenter(find.byIcon(Icons.settings_rounded)));
    await tester.pump(const Duration(seconds: 1));
    expect(find.text('Appearance'), findsNothing);
    expect(find.text('Loading APUSH…'), findsOneWidget);

    // A change made while waiting is not undone by the end of the load.
    final container = ProviderScope.containerOf(
      tester.element(find.byType(MaterialApp)),
    );
    await container.read(appControllerProvider.notifier).setDailyGoal(20);

    arrive.complete();
    await tester.pumpAndSettle();
    expect(find.textContaining('Loading'), findsNothing);
    expect(find.textContaining('Switched to'), findsOneWidget);
    final profile = ProgressRepository(store).loadProfile()!;
    expect((profile.examId, profile.dailyGoalMinutes), ('apush', 20));
    await reveal(tester, find.byKey(const Key('free-response-card')));
    expect(tester.takeException(), isNull);
  });

  testWidgets('a load that fails uncovers the app again', (tester) async {
    final store = a11yStore(examId: 'apgov');
    await pumpPhone(tester, store: store);
    final container = ProviderScope.containerOf(
      tester.element(find.byType(MaterialApp)),
    );
    await expectLater(
      container.read(appControllerProvider.notifier).switchExam('nope'),
      throwsA(isA<FileSystemException>()),
    );
    await tester.pumpAndSettle();
    expect(find.textContaining('Loading'), findsNothing);
    expect(ProgressRepository(store).loadProfile()!.examId, 'apgov');
  });
}
