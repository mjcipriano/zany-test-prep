import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';
import 'package:zany_test_prep/domain/models/backup.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/free_response.dart';
import 'package:zany_test_prep/domain/models/free_response_draft.dart';
import 'package:zany_test_prep/domain/models/progress.dart';
import 'package:zany_test_prep/domain/models/safe_json.dart';
import 'package:zany_test_prep/features/free_response/practice_clock.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';
import '../helpers/pump_app.dart';

Map<String, dynamic> _task({
  Object? parts,
  Object? stimulus,
  String id = 't1',
}) => {
  'id': id,
  'kind': 'Long Essay Question',
  'title': 'A title',
  'minutes': 40,
  'skill': 's',
  'parts':
      parts ??
      [
        {
          'label': 'A',
          'prompt': 'Do it.',
          'rubric': [
            {'points': 1, 'text': 'one'},
            {'points': 2, 'text': 'two'},
          ],
          'answer': 'Done.',
        },
      ],
  if (stimulus != null) 'stimulus': stimulus,
};

void main() {
  group('parsing', () {
    test('reads the whole contract', () {
      final tasks = fixtureTasks('apush');
      expect(tasks, hasLength(3));
      final dbq = tasks.first;
      expect(dbq.kind, 'Document-Based Question');
      expect(dbq.minutes, 60);
      expect(dbq.points, 7);
      expect(dbq.calculator, isNull);
      expect(dbq.stimulus!.parts, hasLength(7));
      expect(dbq.tips, hasLength(2));
      final cart = fixtureTasks('apphysics1').single;
      expect(cart.calculator, isTrue);
      expect(cart.stimulus!.isFigure, isTrue);
      expect(cart.parts.map((p) => p.label), ['A(i)', 'A(ii)', 'B']);
      expect(cart.points, 6);
      expect(cart.parts.first.answerStimulus, isNull);
      expect(cart.parts[1].answerStimulus!.isFigure, isTrue);
      final tally = fixtureTasks('apcsp').single;
      expect(tally.stimulus!.parts[1].isCode, isTrue);
      expect(tally.parts.last.answerStimulus!.isCode, isTrue);
    });

    test('groups tasks by kind in order', () {
      final groups = tasksByKind(fixtureTasks('apush'));
      expect(groups.keys, [
        'Document-Based Question',
        'Short-Answer Question',
        'Long Essay Question',
      ]);
    });

    test('a bundle without tasks has none', () {
      final bundle = ContentBundle.fromJson({
        'exam': {'exam_id': 'x', 'exam_name': 'X', 'domains': <String>[]},
        'skills': {'domains': <Object>[]},
        'lessons': <Object>[],
        'questions': <Object>[],
      });
      expect(bundle.freeResponse, isEmpty);
      expect(bundle.freeResponseTask('t1'), isNull);
    });

    test('unreadable tasks and pieces are left out, not fatal', () {
      expect(FreeResponseTask.listFromJson('nonsense'), isEmpty);
      final tasks = FreeResponseTask.listFromJson([
        7,
        {'id': 'no parts'},
        _task(id: ''),
        _task(),
        _task(), // the same id again
        _task(id: 't2', stimulus: {'title': 'a stimulus with no type'}),
        _task(
          id: 't3',
          parts: [
            {'label': 'A', 'prompt': ''},
            {
              'label': 'B',
              'prompt': 'Ask.',
              'rubric': 'none',
              'answer_stimulus': {'type': 7},
            },
          ],
        ),
      ]);
      expect(tasks.map((t) => t.id), ['t1', 't2', 't3']);
      expect(tasks[1].stimulus, isNull);
      expect(tasks[2].parts.single.label, 'B');
      expect(tasks[2].points, 0);
      expect(tasks[2].parts.single.hasAnswer, isFalse);
    });

    test('parts without a label, or with a repeated one, get their number', () {
      Map<String, dynamic> part(String label) => {
        'label': label,
        'prompt': 'p',
        'rubric': <Object>[],
        'answer': 'a',
      };
      final task = FreeResponseTask.fromJson(
        _task(parts: [part('A'), part(''), part('A')]),
      )!;
      expect(task.parts.map((p) => p.label), ['A', '2', '3']);
    });
  });

  group('scoring', () {
    test('the total is the sum of the ticked rows', () {
      final leq = fixtureTasks('apush').last;
      final part = leq.parts.single;
      expect(leq.points, 6);
      expect(leq.earned({}), 0);
      // Row 2 is worth two points.
      expect(leq.earned({part.mark(0), part.mark(2)}), 3);
      expect(leq.earned({'Z.0', 'A.99'}), 0);
      final all = {for (var i = 0; i < part.rubric.length; i++) part.mark(i)};
      expect(leq.earned(all), 6);
    });

    test('parts add up', () {
      final cart = fixtureTasks('apphysics1').single;
      final marks = {'A(i).0', 'A(i).1', 'B.1'};
      expect(cart.parts.map((p) => p.earned(marks)), [2, 0, 1]);
      expect(cart.earned(marks), 3);
    });

    test('the guide fingerprint follows the rubric, not the prompt', () {
      final a = FreeResponseTask.fromJson(_task())!;
      final same = _task();
      final changed = _task();
      ((same['parts'] as List).first as Map)['prompt'] = 'Do it well.';
      final rubric = ((changed['parts'] as List).first as Map)['rubric'];
      ((rubric as List).first as Map)['text'] = 'another row';
      final b = FreeResponseTask.fromJson(same)!;
      final c = FreeResponseTask.fromJson(changed)!;
      expect(b.guideFingerprint, a.guideFingerprint);
      expect(c.guideFingerprint, isNot(a.guideFingerprint));
    });

    test('best and last are kept; a new total starts the best over', () {
      final progress = AppProgress();
      void save(int earned, int total, String day) {
        progress.recordFreeResponse(
          'x',
          't',
          earned: earned,
          total: total,
          day: day,
        );
      }

      expect(progress.freeResponseScore('x', 't'), isNull);
      save(5, 7, '2026-12-01');
      save(3, 7, '2026-12-02');
      final score = progress.freeResponseScore('x', 't')!;
      expect((score.best, score.last, score.total), (5, 3, 7));
      expect(score.lastDay, '2026-12-02');
      expect(progress.freeResponseScore('y', 't'), isNull);
      save(2, 6, '2026-12-03');
      expect((score.best, score.last, score.total), (2, 2, 6));
    });
  });

  group('storage', () {
    const draft = FreeResponseDraft(
      examId: 'apush',
      taskId: 'saq',
      responses: {'A': 'My words.\nTwo lines.', 'B': ''},
      seconds: 75,
      scoring: true,
      guide: 'abc',
      marks: {'A.0'},
    );

    test('scores and drafts survive a restart', () async {
      final store = MemoryStore();
      final repo = ProgressRepository(store);
      final progress = AppProgress()
        ..recordFreeResponse(
          'apush',
          'saq',
          earned: 2,
          total: 3,
          day: '2026-12-22',
        );
      await repo.saveProgress(progress);
      await repo.saveDrafts(const FreeResponseDrafts().put(draft));

      final again = ProgressRepository(store);
      final score = again.loadProgress().freeResponseScore('apush', 'saq')!;
      expect((score.best, score.last, score.total), (2, 2, 3));
      final loaded = again.loadDrafts().get('apush', 'saq')!;
      expect(loaded.responses, {'A': 'My words.\nTwo lines.'});
      expect(loaded.seconds, 75);
      expect(loaded.scoring, isTrue);
      expect(loaded.marks, {'A.0'});
      expect(loaded.saved, isFalse);

      await again.resetAll();
      expect(again.loadDrafts().isEmpty, isTrue);
      expect(again.loadProgress().freeResponse, isEmpty);
    });

    test('a save from before free response loads, and bad entries are '
        'skipped', () async {
      final old = AppProgress().toJson()..remove('freeResponse');
      (old['game'] as Map)['totalXp'] = 90;
      expect(AppProgress.fromJson(old).freeResponse, isEmpty);
      expect(AppProgress.fromJson(old).game.totalXp, 90);
      final odd = AppProgress.fromJson({
        'freeResponse': {
          'x/a': 'not a score',
          'x/b': {'best': '4', 'last': 3.0},
        },
      });
      expect(odd.freeResponse.keys, ['x/b']);
      expect(odd.freeResponseScore('x', 'b')!.best, 4);

      final store = MemoryStore();
      expect(ProgressRepository(store).loadDrafts().isEmpty, isTrue);
      await store.setString('freeResponseDrafts.v1', '{broken');
      expect(ProgressRepository(store).loadDrafts().isEmpty, isTrue);
    });

    test('a running clock is stored with the moment it was read', () {
      final at = DateTime(2026, 12, 27, 16);
      FreeResponseDraft at75(DateTime? runningAt) => FreeResponseDraft.fromJson(
        FreeResponseDraft(
          examId: 'apush',
          taskId: 'saq',
          seconds: 75,
          runningAt: runningAt,
        ).toJson(),
      )!;
      final running = at75(at);
      expect(running.secondsRunningOn(at.add(const Duration(minutes: 5))), 375);
      expect(running.secondsRunningOn(at.add(const Duration(hours: 4))), null);
      // The phone's clock was set back.
      expect(
        running.secondsRunningOn(at.subtract(const Duration(hours: 1))),
        null,
      );
      expect(at75(null).secondsRunningOn(at), null);
      // Started and put down within the first second: worth keeping.
      final fresh = FreeResponseDraft(
        examId: 'apush',
        taskId: 'saq',
        runningAt: at,
      );
      expect(const FreeResponseDrafts().put(fresh).isEmpty, isFalse);
    });

    test('a blank draft is not kept', () {
      const blank = FreeResponseDraft(
        examId: 'apush',
        taskId: 'saq',
        responses: {'A': '  '},
      );
      final drafts = const FreeResponseDrafts().put(draft);
      expect(drafts.put(blank).isEmpty, isTrue);
    });

    test('a backup carries scores and drafts; an old one has neither', () {
      final data = BackupData(
        profile: null,
        progress: AppProgress()
          ..recordFreeResponse(
            'apush',
            'saq',
            earned: 1,
            total: 3,
            day: '2026-12-22',
          ),
        onboarded: true,
        drafts: const FreeResponseDrafts().put(draft),
      );
      final back = decodeBackup(encodeBackup(data)).data!;
      expect(back.progress.freeResponseScore('apush', 'saq')!.best, 1);
      expect(back.drafts.get('apush', 'saq')!.marks, {'A.0'});

      final plain = BackupData(
        profile: null,
        progress: AppProgress(),
        onboarded: true,
      );
      final raw = encodeBackup(plain);
      expect(raw, isNot(contains('freeResponseDrafts')));
      expect(decodeBackup(raw).data!.drafts.isEmpty, isTrue);
    });
  });

  test('the clock banks time across pauses and follows the wall clock', () {
    var now = DateTime(2026, 12, 22, 9);
    void pass(int seconds) => now = now.add(Duration(seconds: seconds));
    final clock = PracticeClock(now: () => now, seconds: 10);
    addTearDown(clock.dispose);
    pass(100); // not started: nothing counts
    expect(clock.seconds, 10);
    clock.start();
    pass(50); // no ticks needed: the phone may have been asleep
    expect(clock.seconds, 60);
    clock.pause();
    pass(500);
    expect(clock.seconds, 60);
    clock.start();
    pass(-3600); // the phone's time was set back
    expect(clock.seconds, 60);
    clock.reset();
    expect((clock.seconds, clock.running), (0, false));
    expect(clockText(5), '0:05');
    expect(clockText(3730), '62:10');
  });

  test('saving a score pays XP once a day per task', () async {
    final store = a11yStore(examId: 'apush');
    final container = ProviderContainer(
      overrides: testOverrides(store, content: repositoryWithTasks()),
    );
    addTearDown(container.dispose);
    final before = await container.read(appControllerProvider.future);
    final xp = before.progress.game.totalXp;
    final app = container.read(appControllerProvider.notifier);
    final [dbq, saq, ...] = before.bundle.freeResponse;

    final first = await app.saveFreeResponseScore(task: saq, earned: 1);
    expect(first!.xpGained, 20);
    final second = await app.saveFreeResponseScore(task: saq, earned: 3);
    expect(second, isNull);
    final other = await app.saveFreeResponseScore(task: dbq, earned: 0);
    expect(other!.xpGained, 20);

    final loaded = ProgressRepository(store).loadProgress();
    expect(loaded.game.totalXp, xp + 40);
    final score = loaded.freeResponseScore('apush', saq.id)!;
    expect((score.best, score.last), (3, 3));
    expect(asMap(loaded.toJson()['freeResponse']), hasLength(2));
  });
}
