import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:zany_test_prep/core/notifications/local_notification_gateway.dart';
import 'package:zany_test_prep/domain/models/reminder_settings.dart';

import '../test/helpers/device_flows.dart';
import 'support.dart';

/// What a student does, on a device: a lesson, a free-response task with a
/// restart in the middle, a practice test with a source set, a reminder. The
/// steps are in test/helpers/device_flows.dart and also run headlessly
/// (test/widget/device_flows_test.dart).
void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  setUp(clearStorage);

  testWidgets('onboarding and the first lesson', (tester) async {
    await startApp(tester);
    await onboardOnPhone(tester);
    await lessonFlow(tester);
  });

  testWidgets('from the SAT to a free-response task in AP U.S. History', (
    tester,
  ) async {
    await startApp(tester);
    await onboardOnPhone(tester);
    await switchExamOnHome(tester, 'apush');
    await freeResponseFlow(tester, restart: () => startApp(tester));
  });

  testWidgets('a practice test in AP World History', (tester) async {
    await storeProfile('apworld');
    await startApp(tester);
    await waitFor(tester, homeTitle);
    await historyTestFlow(tester);
  });

  testWidgets(
    'the daily reminder is scheduled and canceled',
    (tester) async {
      await storeProfile(
        'apgov',
        reminders: const ReminderSettings(enabled: true),
      );
      await startApp(tester);
      await waitFor(tester, homeTitle);

      // tools/dev/device_tests.sh grants the permission as soon as the app is
      // installed. Without it, switching the reminder on would open Android's
      // question over the app, which nothing here can answer.
      final gateway = LocalNotificationGateway();
      var allowed = false;
      for (var i = 0; i < 20 && !allowed; i++) {
        allowed = await gateway.notificationsAllowed() ?? false;
        if (!allowed) await tester.pump(const Duration(seconds: 1));
      }
      if (!allowed) {
        // ignore: avoid_print
        print(
          'REMINDER no notification permission: scheduling and canceling were '
          'tested, switching the reminder on was not',
        );
      }
      await reminderFlow(
        tester,
        pending: () async =>
            (await FlutterLocalNotificationsPlugin()
                    .pendingNotificationRequests())
                .length,
        allowed: allowed,
      );
    },
    skip: defaultTargetPlatform != TargetPlatform.android,
  );
}
