import 'dart:async';
import 'dart:io';
import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/data/repositories/content_repository.dart';
import 'package:zany_test_prep/data/repositories/json_asset.dart';
import 'package:zany_test_prep/domain/models/avatar_catalog.dart';

import '../helpers/adaptive_fixtures.dart';
import '../helpers/split_exam.dart';

Future<ByteData> _fromDisk(String path) async =>
    ByteData.sublistView(await File(path).readAsBytes());

void main() {
  test('enabledExams reads the rich exams.json shape', () async {
    final repo = ContentRepository(
      reader: (path) async => '''
{"enabled": ["sat", "act"],
 "exams": [
   {"id": "sat", "name": "SAT", "display_name": "Digital SAT", "tagline": "RW & Math"},
   {"id": "act", "name": "ACT", "display_name": "ACT", "tagline": "Four sections"},
   {"id": "ap", "name": "AP", "display_name": "AP"}
 ]}''',
    );
    final exams = await repo.enabledExams();
    expect(exams.map((e) => e.id).toList(), ['sat', 'act']);
    expect(exams.first.displayName, 'Digital SAT');
    expect(exams.last.tagline, 'Four sections');
    expect(await repo.enabledExamIds(), ['sat', 'act']);
  });

  test('enabledExams tolerates the legacy id-only shape', () async {
    final repo = ContentRepository(
      reader: (path) async => '{"enabled": ["sat"]}',
    );
    final exams = await repo.enabledExams();
    expect(exams.length, 1);
    expect(exams.single.id, 'sat');
    expect(exams.single.name, 'SAT');
  });

  test('enabled ids missing a descriptor still appear', () async {
    final repo = ContentRepository(
      reader: (path) async =>
          '{"enabled": ["sat", "act"], "exams": [{"id": "sat", "name": "SAT"}]}',
    );
    final exams = await repo.enabledExams();
    expect(exams.map((e) => e.id).toList(), ['sat', 'act']);
    expect(exams.last.name, 'ACT');
  });

  test('loadBundle caches per exam id', () async {
    var reads = 0;
    final repo = ContentRepository(
      reader: (path) async {
        reads++;
        return '{"exam": {"exam_id": "x", "exam_name": "X"}, '
            '"skills": {"domains": []}, "lessons": [], "questions": []}';
      },
    );
    final a = await repo.loadBundle('x');
    final b = await repo.loadBundle('x');
    expect(identical(a, b), isTrue);
    expect(reads, 1);
    await repo.loadBundle('y');
    expect(reads, 2);
  });

  test(
    'two calls at once share a load, and a failed one can be retried',
    () async {
      var reads = 0;
      final repo = ContentRepository(
        reader: (path) async {
          if (++reads == 1) throw const FileSystemException('gone');
          return File(path).readAsString();
        },
      );
      await expectLater(
        repo.loadBundle('apgov'),
        throwsA(isA<FileSystemException>()),
      );
      final both = await Future.wait([
        repo.loadBundle('apgov'),
        repo.loadBundle('apgov'),
      ]);
      expect(identical(both.first, both.last), isTrue);
      expect(reads, 2);
    },
  );

  test('the first file is a whole exam without its practice bank', () async {
    final desk = BankDesk();
    final first = await desk.repository.loadBundle('apush');
    final all = await desk.repository.loadAll('apush');
    expect((first.complete, all.complete), (false, true));
    expect(first.bankSize, greaterThan(500));
    expect(all.lessons, same(first.lessons));
    expect(all.freeResponse, isNotEmpty);
    // The order is that of the exam in one file: the bank comes last.
    expect(
      [for (final q in all.questions) q.id],
      [for (final q in realBundle('apush').questions) q.id],
    );
    for (final lesson in first.lessons) {
      expect(first.questionsFor(lesson).length, lesson.questionIds.length);
    }
    final banked = all.questions.last.id;
    expect(first.question(banked), isNull);
    expect((first.mayHave(banked), first.isInBank(banked)), (true, true));
    expect((all.mayHave(banked), all.isInBank(banked)), (true, false));
    // Nothing else is taken for a question of this exam.
    for (final id in ['apworld-wh-q01', 'apus-q', 'gone']) {
      expect(first.mayHave(id), isFalse, reason: id);
    }
    expect(first.mayHave('apush-gone'), isTrue); // cannot be known yet
    expect(all.mayHave('apush-gone'), isFalse);
    expect(() => first.questions, throwsAssertionError);
  });

  // The path the app takes (no reader): the bytes are parsed in a background
  // isolate and the models come back.
  test('a bundle parsed in the background is the same bundle', () async {
    final repo = ContentRepository(readBytes: _fromDisk);
    for (final exam in ['apush', 'apphysics1', 'apcsp']) {
      final here = realBundle(exam);
      final there = await repo.loadAll(exam);
      expect(there.exam.contentFingerprint, here.exam.contentFingerprint);
      expect(there.lessons.length, here.lessons.length);
      expect(there.freeResponse.length, here.freeResponse.length);
      expect(there.questions.length, here.questions.length);
      for (final q in here.questions) {
        final other = there.question(q.id)!;
        // Enums stay the same objects, so == and switch still work on them.
        expect(identical(other.difficulty, q.difficulty), isTrue);
        expect(identical(other.type, q.type), isTrue);
        expect(other.prompt, q.prompt);
        expect(other.correctChoice, q.correctChoice);
        expect(other.stimulus?.figure, q.stimulus?.figure);
        expect(other.stimulus?.text, q.stimulus?.text);
      }
    }
    final catalog = await loadJsonAsset(
      'assets/avatar/manifest/avatar_catalog.json',
      AvatarCatalog.fromJson,
      readBytes: _fromDisk,
    );
    expect(catalog.avatars, isNotEmpty);
  });

  test('loading the SAT leaves this isolate free to draw frames', () async {
    final repo = ContentRepository(readBytes: _fromDisk);
    final clock = Stopwatch()..start();
    var last = Duration.zero;
    var longest = Duration.zero;
    void turn() {
      final now = clock.elapsed;
      if (now - last > longest) longest = now - last;
      last = now;
    }

    final ticker = Timer.periodic(
      const Duration(milliseconds: 2),
      (_) => turn(),
    );
    final bundle = await repo.loadAll('sat');
    final total = clock.elapsed;
    turn();
    ticker.cancel();
    expect(bundle.questions.length, greaterThan(30000));
    // Parsed here, the longest stop is nearly the whole of the load. What
    // remains is copying the bytes and waiting for the garbage collector.
    expect(longest, lessThan(total * 0.5), reason: '$longest of $total');
  });
}
