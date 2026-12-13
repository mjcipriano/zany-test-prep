import '../models/content_bundle.dart';
import '../models/progress.dart';
import 'leveling.dart';
import 'scoring.dart';
import 'streak_engine.dart';

/// How accurately one skill has been answered so far.
class SkillAccuracy {
  const SkillAccuracy(this.name, this.accuracy, this.attempts);
  final String name;
  final double accuracy;
  final int attempts;
}

/// Attempt/accuracy totals for one exam domain (section).
class DomainStats {
  DomainStats(this.id);
  final String id;
  int attempts = 0;
  int correct = 0;
  double get accuracy => attempts == 0 ? 0 : correct / attempts;
}

/// Everything the Progress screen shows, aggregated from saved progress:
/// totals, per-domain accuracy, recent XP history and the weakest skills.
class ProgressStats {
  const ProgressStats({
    required this.level,
    required this.totalXp,
    required this.streak,
    required this.survivalBest,
    required this.questionsAnswered,
    required this.overallAccuracy,
    required this.domains,
    required this.last14,
    required this.heatmap,
    required this.weakestSkills,
  });

  /// Below this the accuracy is too noisy to map to a meaningful scaled score.
  static const minForEstimate = 20;

  /// A skill needs this many attempts before it can count as a weak spot.
  static const minAttemptsForSkill = 4;

  final int level;
  final int totalXp;
  final int streak;
  final int survivalBest;
  final int questionsAnswered;
  final double overallAccuracy;
  final List<DomainStats> domains; // in the exam's domain order
  /// XP per day for the last 14 and the last 70 days, oldest first, ending
  /// today.
  final List<int> last14;
  final List<int> heatmap;

  /// Up to five skills with the lowest accuracy, among those attempted at
  /// least [minAttemptsForSkill] times.
  final List<SkillAccuracy> weakestSkills;

  bool get scoreReady =>
      domains.isNotEmpty && domains.every((d) => d.attempts >= minForEstimate);

  int predictedFor(DomainStats d, ExamScoring scoring) =>
      scoring.sectionScore(d.correct, d.attempts);

  int predictedComposite(ExamScoring scoring) => scoring.composite({
    for (final d in domains) d.id: predictedFor(d, scoring),
  });

  /// Aggregates [p] against [bundle]'s questions; [now] is "today" for the
  /// streak and the XP history (defaults to the current time).
  factory ProgressStats.from(
    AppProgress p,
    ContentBundle bundle, {
    DateTime? now,
  }) {
    const level = LevelEngine();
    var answered = 0, correct = 0;
    final byDomain = {for (final d in bundle.domainIds) d: DomainStats(d)};
    final bySkillCorrect = <String, int>{};
    final bySkillAtt = <String, int>{};
    for (final st in p.questionStats.values) {
      final q = bundle.question(st.questionId);
      if (q == null) continue;
      answered += st.attempts;
      correct += st.correct;
      final ds = byDomain.putIfAbsent(q.domain, () => DomainStats(q.domain));
      ds.attempts += st.attempts;
      ds.correct += st.correct;
      bySkillAtt[q.skill] = (bySkillAtt[q.skill] ?? 0) + st.attempts;
      bySkillCorrect[q.skill] = (bySkillCorrect[q.skill] ?? 0) + st.correct;
    }
    final weak = <SkillAccuracy>[];
    bySkillAtt.forEach((skill, att) {
      if (att >= minAttemptsForSkill) {
        weak.add(
          SkillAccuracy(
            bundle.skillName(skill),
            (bySkillCorrect[skill] ?? 0) / att,
            att,
          ),
        );
      }
    });
    weak.sort((a, b) => a.accuracy.compareTo(b.accuracy));

    final today = now ?? DateTime.now();
    List<int> xpForLast(int days) => [
      for (var i = days - 1; i >= 0; i--)
        p.history[dayKey(today.subtract(Duration(days: i)))]?.xp ?? 0,
    ];

    return ProgressStats(
      level: level.levelForXp(p.game.totalXp),
      totalXp: p.game.totalXp,
      streak: const StreakEngine().displayedStreak(
        lastActiveDay: p.game.lastActiveDay,
        currentStreak: p.game.currentStreak,
        today: today,
      ),
      survivalBest: p.game.survivalBest,
      questionsAnswered: answered,
      overallAccuracy: answered == 0 ? 0 : correct / answered,
      domains: byDomain.values.toList(),
      last14: xpForLast(14),
      heatmap: xpForLast(70),
      weakestSkills: weak.take(5).toList(),
    );
  }
}
