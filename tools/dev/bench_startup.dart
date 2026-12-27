// How long an exam's bundle takes to load, and how long the isolate that
// draws the screen is stopped meanwhile. Run from the repository root,
// compiled as the released app is:
//
//   dart compile exe tools/dev/bench_startup.dart -o /tmp/bench_startup
//   /tmp/bench_startup sat
//
// "before" is the app up to v3.19.0: text made in another isolate (what
// rootBundle.loadString does), JSON and models on the UI isolate. "after" is
// lib/data/repositories/json_asset.dart. A computer's numbers are not a
// phone's: only the difference between the two carries over.
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:zany_test_prep/domain/models/content_bundle.dart';

Future<ContentBundle> before(Uint8List bytes) async {
  final text = await Isolate.run(() => utf8.decode(bytes));
  return ContentBundle.fromJson(jsonDecode(text) as Map<String, dynamic>);
}

Future<ContentBundle> after(Uint8List bytes) => Isolate.run(
  () => ContentBundle.fromJson(
    utf8.decoder.fuse(json.decoder).convert(bytes)! as Map<String, dynamic>,
  ),
);

/// Runs [load] and prints its time and the longest this isolate went without
/// getting back to its event loop, where frames are drawn.
Future<void> time(String name, Future<ContentBundle> Function() load) async {
  final clock = Stopwatch()..start();
  var last = Duration.zero;
  var longest = Duration.zero;
  void turn() {
    final now = clock.elapsed;
    if (now - last > longest) longest = now - last;
    last = now;
  }

  final ticker = Timer.periodic(const Duration(milliseconds: 2), (_) => turn());
  final bundle = await load();
  final total = clock.elapsedMilliseconds;
  turn();
  ticker.cancel();
  stdout.writeln(
    '$name: ${bundle.questions.length} questions in $total ms, '
    'UI isolate stopped for up to ${longest.inMilliseconds} ms',
  );
}

Future<void> main(List<String> exams) async {
  for (final exam in exams.isEmpty ? ['sat', 'act'] : exams) {
    final clock = Stopwatch()..start();
    final file = File('assets/content/$exam.bundle.json');
    final bytes = await file.readAsBytes();
    stdout.writeln('$exam: read in ${clock.elapsedMilliseconds} ms');
    for (var run = 0; run < 3; run++) {
      await time('  before', () => before(bytes));
      await time('  after ', () => after(bytes));
    }
  }
}
