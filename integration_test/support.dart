import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:zany_test_prep/app/app.dart';
import 'package:zany_test_prep/core/sound_service.dart';
import 'package:zany_test_prep/domain/models/profile.dart';
import 'package:zany_test_prep/domain/models/reminder_settings.dart';

/// Starts the app as a tap on its icon would, on whatever is stored on the
/// device: real content, storage and notifications; only the sound is off.
/// Called again, it is a restart: everything held in memory is dropped.
Future<void> startApp(
  WidgetTester tester, {
  List<Override> overrides = const [],
}) async {
  await tester.pumpWidget(const SizedBox());
  SharedPreferences.resetStatic(); // read from the disk again
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        soundServiceProvider.overrideWithValue(NoopSoundService()),
        ...overrides,
      ],
      child: const ZanyTestPrepApp(),
    ),
  );
}

/// Leaves the device as after a fresh install.
Future<void> clearStorage() async =>
    (await SharedPreferences.getInstance()).clear();

/// Leaves the device as after onboarding for [examId].
Future<void> storeProfile(
  String examId, {
  ReminderSettings reminders = const ReminderSettings(),
}) async {
  await clearStorage();
  final prefs = await SharedPreferences.getInstance();
  final profile = UserProfile.initial(
    examId,
    10,
  ).copyWith(reminders: reminders);
  await prefs.setString('profile.v1', jsonEncode(profile.toJson()));
  await prefs.setString('onboarded.v1', 'true');
}
