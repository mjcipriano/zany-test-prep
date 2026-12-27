import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/core/notifications/notification_gateway.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';
import 'package:zany_test_prep/domain/models/reminder_settings.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/device_flows.dart';
import '../helpers/fake_notification_gateway.dart';

// The steps of the emulator tests (integration_test/), run headlessly on the
// shipped content, so that the emulator is not the first to try them. As
// there, animations are off (Android's "Remove animations").

Future<void> _start(
  WidgetTester tester, {
  required MemoryStore store,
  NotificationGateway? notifications,
}) async {
  tester.platformDispatcher.accessibilityFeaturesTestValue =
      const FakeAccessibilityFeatures(disableAnimations: true);
  addTearDown(tester.platformDispatcher.clearAccessibilityFeaturesTestValue);
  await pumpPhone(tester, store: store, notifications: notifications);
}

void main() {
  setUpAll(() async {
    if (kRealFontsAvailable) await loadRealFonts();
  });

  testWidgets('onboarding and the first lesson of the SAT', (tester) async {
    await _start(tester, store: MemoryStore());
    await onboardOnPhone(tester);
    await lessonFlow(tester);
  });

  testWidgets('free response in AP U.S. History, with a restart', (
    tester,
  ) async {
    final store = MemoryStore();
    await _start(tester, store: store);
    await onboardOnPhone(tester);
    await switchExamOnHome(tester, 'apush');
    await freeResponseFlow(
      tester,
      restart: () async {
        await tester.pumpWidget(const SizedBox());
        await _start(tester, store: store);
      },
    );
    expect(homeTitle, findsOneWidget);
  });

  for (final exam in ['apush', 'apworld', 'apeuro']) {
    testWidgets('a practice test in $exam reaches a source set', (
      tester,
    ) async {
      await _start(tester, store: a11yStore(examId: exam));
      await historyTestFlow(tester);
    });
  }

  for (final allowed in [true, false]) {
    testWidgets('the daily reminder, permission given: $allowed', (
      tester,
    ) async {
      final gateway = FakeNotificationGateway(allowed: allowed);
      final store = a11yStore(examId: 'apgov');
      final repo = ProgressRepository(store);
      await repo.saveProfile(
        repo.loadProfile()!.copyWith(
          reminders: const ReminderSettings(enabled: true),
        ),
      );
      await _start(tester, store: store, notifications: gateway);
      await reminderFlow(
        tester,
        pending: () async => gateway.pending.length,
        allowed: allowed,
      );
      expect(gateway.permissionRequests, allowed ? 1 : 0);
    });
  }
}
