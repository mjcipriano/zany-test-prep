import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/progress.dart';
import 'package:zany_test_prep/domain/services/progress_stats.dart';

import '../helpers/adaptive_fixtures.dart';

final _now = DateTime(2026, 5, 10, 18);

/// Two domains; `alg` and `geo` in math, `main` in reading.
final _bundle = syntheticBundle(
  skills: const [
    ('math', 'algebra', 'alg'),
    ('math', 'geometry', 'geo'),
    ('reading', 'ideas', 'main'),
  ],
);

void _answer(AppProgress p, String skill, int q, int attempts, int correct) {
  final id = 'sat-$skill-easy-q$q';
  p.questionStats[id] = QuestionStat(
    questionId: id,
    attempts: attempts,
    correct: correct,
  );
}

void main() {
  test('an empty history gives zeros, not divisions by zero', () {
    final s = ProgressStats.from(AppProgress(), _bundle, now: _now);
    expect(s.questionsAnswered, 0);
    expect(s.overallAccuracy, 0);
    expect(s.domains.map((d) => d.id), ['math', 'reading']);
    expect(s.domains.every((d) => d.accuracy == 0), isTrue);
    expect(s.weakestSkills, isEmpty);
    expect(s.scoreReady, isFalse);
    expect(s.last14, List.filled(14, 0));
    expect(s.heatmap, hasLength(70));
  });

  test('totals and per-domain accuracy follow the question stats', () {
    final p = AppProgress();
    _answer(p, 'alg', 0, 4, 3);
    _answer(p, 'geo', 0, 6, 3);
    _answer(p, 'main', 0, 10, 9);
    // A question the bundle no longer ships is ignored.
    p.questionStats['gone'] = QuestionStat(
      questionId: 'gone',
      attempts: 50,
      correct: 0,
    );

    final s = ProgressStats.from(p, _bundle, now: _now);
    expect(s.questionsAnswered, 20);
    expect(s.overallAccuracy, closeTo(15 / 20, 1e-9));
    final math = s.domains.firstWhere((d) => d.id == 'math');
    expect(math.attempts, 10);
    expect(math.accuracy, closeTo(0.6, 1e-9));
    expect(
      s.domains.firstWhere((d) => d.id == 'reading').accuracy,
      closeTo(0.9, 1e-9),
    );
  });

  test('weakest skills are sorted, and need a few attempts to count', () {
    final p = AppProgress();
    _answer(p, 'alg', 0, 4, 3); // 75%
    _answer(p, 'geo', 0, 6, 3); // 50%
    _answer(p, 'main', 0, 3, 0); // 0%, but only 3 attempts
    final s = ProgressStats.from(p, _bundle, now: _now);
    expect(s.weakestSkills.map((w) => w.accuracy), [0.5, 0.75]);
    expect(s.weakestSkills.first.attempts, 6);
  });

  test('the score estimate waits for enough answers in every domain', () {
    final p = AppProgress();
    _answer(p, 'alg', 0, ProgressStats.minForEstimate, 10);
    expect(ProgressStats.from(p, _bundle, now: _now).scoreReady, isFalse);
    _answer(p, 'main', 0, ProgressStats.minForEstimate, 10);
    expect(ProgressStats.from(p, _bundle, now: _now).scoreReady, isTrue);
  });

  test('XP history ends today and is oldest first', () {
    final p = AppProgress()
      ..recordDay(dayKey(_now), xp: 30)
      ..recordDay(dayKey(_now.subtract(const Duration(days: 1))), xp: 20)
      ..recordDay(dayKey(_now.subtract(const Duration(days: 13))), xp: 5)
      ..recordDay(dayKey(_now.subtract(const Duration(days: 14))), xp: 99);
    final s = ProgressStats.from(p, _bundle, now: _now);
    expect(s.last14.first, 5);
    expect(s.last14.sublist(12), [20, 30]);
    expect(s.last14.reduce((a, b) => a + b), 55);
    // The 70-day heatmap reaches back far enough to include day 14.
    expect(s.heatmap.last, 30);
    expect(s.heatmap[70 - 15], 99);
  });
}
