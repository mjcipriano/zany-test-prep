import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/data/repositories/content_repository.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';

import '../test/helpers/device_flows.dart';
import 'support.dart';

/// Times the start of the app with the two biggest exams and prints it, in
/// lines that begin with STARTUP. `flutter test` runs a debug build, and an
/// emulator is not a phone, so read the lines against each other: "as in
/// v3.19.0" parses the bundle on the UI isolate, which is how it was done up
/// to that version.
void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  for (final exam in ['sat', 'act']) {
    testWidgets('$exam loads while the screen keeps moving', (tester) async {
      // Every frame is drawn as in the app, not only those a test asks for.
      binding.framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;
      addTearDown(
        () => binding.framePolicy =
            LiveTestWidgetsFlutterBindingFramePolicy.fadePointers,
      );
      await storeProfile(exam);

      final before = _Load(inBackground: false);
      await before.run(tester);
      _print('$exam, as in v3.19.0: $before');
      final now = _Load(inBackground: true);
      await now.run(tester);
      _print('$exam: $now');

      expect(now.parseGap, lessThan(before.parseGap));
    });
  }
}

// ignore: avoid_print
void _print(String text) => print('STARTUP $text');

/// One start of the app: how long the bundle took to read and to parse, and
/// the longest time between two frames during each.
class _Load {
  _Load({required this.inBackground});

  final bool inBackground;
  var read = Duration.zero;
  var readGap = Duration.zero;
  var parse = Duration.zero;
  var parseGap = Duration.zero;
  var home = Duration.zero;

  Future<void> run(WidgetTester tester) async {
    final clock = Stopwatch()..start();
    var last = Duration.zero;
    var longest = Duration.zero;
    void frame() {
      final now = clock.elapsed;
      if (now - last > longest) longest = now - last;
      last = now;
    }

    // The longest gap since the last call, up to this moment.
    Duration gap() {
      frame();
      final out = longest;
      longest = Duration.zero;
      return out;
    }

    // Frame callbacks cannot be taken back, so this one stops listening.
    SchedulerBinding.instance.addPersistentFrameCallback((_) {
      if (clock.isRunning) frame();
    });

    Future<T> timedRead<T>(Future<T> Function() readAsset) async {
      gap();
      final start = clock.elapsed;
      final asset = await readAsset();
      read = clock.elapsed - start;
      readGap = gap();
      return asset;
    }

    void parsed(Duration loadStart) {
      parse = clock.elapsed - loadStart - read;
      parseGap = gap();
    }

    final content = inBackground
        ? _Repository(
            readBytes: (path) =>
                timedRead<ByteData>(() => rootBundle.load(path)),
            onLoaded: parsed,
            clock: clock,
          )
        : _Repository(
            reader: (path) => timedRead<String>(
              () => rootBundle.loadString(path, cache: false),
            ),
            onLoaded: parsed,
            clock: clock,
          );
    await startApp(
      tester,
      overrides: [contentRepositoryProvider.overrideWithValue(content)],
    );
    while (homeTitle.evaluate().isEmpty) {
      await tester.pump(const Duration(milliseconds: 20));
    }
    home = clock.elapsed;
    clock.stop();
    await tester.pumpAndSettle();
  }

  @override
  String toString() =>
      'read ${read.inMilliseconds} ms '
      '(longest frame gap ${readGap.inMilliseconds} ms), '
      'parse ${parse.inMilliseconds} ms '
      '(longest frame gap ${parseGap.inMilliseconds} ms), '
      'home on the screen after ${home.inMilliseconds} ms';
}

class _Repository extends ContentRepository {
  _Repository({
    super.reader,
    super.readBytes,
    required this.onLoaded,
    required this.clock,
  });

  final void Function(Duration start) onLoaded;
  final Stopwatch clock;

  @override
  Future<ContentBundle> loadBundle(String examId) async {
    final start = clock.elapsed;
    final bundle = await super.loadBundle(examId);
    onLoaded(start);
    return bundle;
  }
}
