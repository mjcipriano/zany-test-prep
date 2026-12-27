import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:zany_test_prep/app/all_questions.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/data/repositories/content_repository.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';

import '../test/helpers/device_flows.dart';
import 'support.dart';

/// Times the start of the app with the two biggest exams and prints it, in
/// lines that begin with STARTUP: once the way it is now (Home after the
/// exam's first file, the practice bank behind it) and once "as in v3.19.0"
/// (everything first, on the UI isolate). An emulator is not a phone, and a
/// debug build is not what is released, so read the lines against each other;
/// tools/dev/device_tests.sh runs this file in profile mode as well.
void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('Home comes sooner than with the whole exam', (tester) async {
    // Every frame is drawn as in the app, not only those a test asks for.
    binding.framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;
    addTearDown(
      () => binding.framePolicy =
          LiveTestWidgetsFlutterBindingFramePolicy.fadePointers,
    );
    await _start(tester, 'apgov', asBefore: false); // the first is slower

    for (final exam in ['sat', 'act']) {
      Duration? now, before;
      for (var round = 0; round < 2; round++) {
        final old = await _start(tester, exam, asBefore: true);
        final new_ = await _start(tester, exam, asBefore: false);
        if (before == null || old < before) before = old;
        if (now == null || new_ < now) now = new_;
      }
      expect(now, lessThan(before!), reason: exam);
    }
  });
}

/// The exam as the app loaded it up to v3.19.0: whole, and read as text and
/// parsed on the UI isolate.
class _WholeExam extends ContentRepository {
  final _onThisIsolate = ContentRepository(
    reader: (path) => rootBundle.loadString(path, cache: false),
  );

  Future<ContentBundle>? _whole; // one exam is all this one is asked for

  @override
  Future<ContentBundle> loadBundle(String examId) =>
      _whole ??= _onThisIsolate.loadAll(examId);
}

/// Starts the app for [exam], prints how long Home and then all questions
/// took and the longest time between two frames meanwhile, and returns the
/// time to Home.
Future<Duration> _start(
  WidgetTester tester,
  String exam, {
  required bool asBefore,
}) async {
  await storeProfile(exam);
  final clock = Stopwatch()..start();
  var last = Duration.zero;
  var longest = Duration.zero;
  void frame() {
    final now = clock.elapsed;
    if (now - last > longest) longest = now - last;
    last = now;
  }

  // The longest gap since the last call, up to this moment.
  int gap() {
    frame();
    final out = longest.inMilliseconds;
    longest = Duration.zero;
    return out;
  }

  // Frame callbacks cannot be taken back, so this one stops listening.
  SchedulerBinding.instance.addPersistentFrameCallback((_) {
    if (clock.isRunning) frame();
  });

  await startApp(
    tester,
    overrides: [
      if (asBefore) contentRepositoryProvider.overrideWithValue(_WholeExam()),
    ],
  );
  Future<void> until(bool Function() done) async {
    while (!done()) {
      await tester.pump(const Duration(milliseconds: 10));
    }
  }

  await until(() => homeTitle.evaluate().isNotEmpty);
  final home = clock.elapsed;
  final homeGap = gap();
  final container = ProviderScope.containerOf(
    tester.element(find.byType(MaterialApp)),
  );
  await until(() => container.read(allQuestionsProvider(exam)).hasValue);
  final all = clock.elapsed;
  final allGap = gap();
  clock.stop();
  // ignore: avoid_print
  print(
    'STARTUP $exam${asBefore ? ', as in v3.19.0' : ''} '
    '(${kProfileMode ? 'profile' : 'debug'}): '
    'home after ${home.inMilliseconds} ms (longest frame gap $homeGap ms), '
    'all questions after ${all.inMilliseconds} ms (longest gap $allGap ms)',
  );
  await tester.pumpAndSettle();
  return home;
}
