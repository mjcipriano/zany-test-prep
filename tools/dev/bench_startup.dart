// How long an exam takes to load, and how long the isolate that draws the
// screen is stopped meanwhile. Run from the repository root, compiled as the
// released app is:
//
//   dart compile exe tools/dev/bench_startup.dart -o /tmp/bench_startup
//   /tmp/bench_startup sat
//
// "whole, here" is the app up to v3.19.0: everything before Home, text made in
// another isolate (what rootBundle.loadString does), JSON and models on the UI
// isolate. Now Home waits for "first file" only, and "bank" follows behind it
// (lib/data/repositories/json_asset.dart). A computer's numbers are not a
// phone's: only the difference between the lines carries over.
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/question.dart';

List<Question> _questions(Map<String, dynamic> json) => [
  for (final q in json['questions'] as List)
    Question.fromJson(q as Map<String, dynamic>),
];

/// Both files on this isolate; their questions.
Future<int> wholeHere(List<Uint8List> files) async {
  final texts = await Isolate.run(() => files.map(utf8.decode).toList());
  final first = jsonDecode(texts.first) as Map<String, dynamic>;
  final bundle = ContentBundle.fromJson({...first, 'bank': 0});
  return bundle.questions.length +
      [
        for (final text in texts.skip(1))
          _questions(jsonDecode(text) as Map<String, dynamic>),
      ].fold(0, (sum, bank) => sum + bank.length);
}

Map<String, dynamic> _decode(Uint8List bytes) =>
    utf8.decoder.fuse(json.decoder).convert(bytes)! as Map<String, dynamic>;

Future<int> firstFile(Uint8List bytes) async => (await Isolate.run(
  () => ContentBundle.fromJson({..._decode(bytes), 'bank': 0}),
)).questions.length;

Future<int> bank(Uint8List bytes) async => (await Isolate.run(
  () => QuestionBank(_questions(_decode(bytes))),
)).questions.length;

/// Runs [load] and prints its time and the longest this isolate went without
/// getting back to its event loop, where frames are drawn.
Future<void> time(String name, Future<int> Function() load) async {
  final clock = Stopwatch()..start();
  var last = Duration.zero;
  var longest = Duration.zero;
  void turn() {
    final now = clock.elapsed;
    if (now - last > longest) longest = now - last;
    last = now;
  }

  final ticker = Timer.periodic(const Duration(milliseconds: 2), (_) => turn());
  final count = await load();
  final total = clock.elapsedMilliseconds;
  turn();
  ticker.cancel();
  stdout.writeln(
    '$name: $count questions in $total ms, '
    'UI isolate stopped for up to ${longest.inMilliseconds} ms',
  );
}

Future<void> main(List<String> exams) async {
  for (final exam in exams.isEmpty ? ['sat', 'act'] : exams) {
    final files = [
      for (final part in ['bundle', 'bank'])
        File('assets/content/$exam.$part.json').readAsBytesSync(),
    ];
    stdout.writeln(exam);
    for (var run = 0; run < 3; run++) {
      await time('  whole, here', () => wholeHere(files));
      await time('  first file ', () => firstFile(files.first));
      await time('  bank       ', () => bank(files.last));
    }
  }
}
