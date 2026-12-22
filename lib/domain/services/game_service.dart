import '../models/avatar_catalog.dart';
import '../models/content_bundle.dart';
import '../models/difficulty.dart';
import '../models/lesson.dart';
import '../models/profile.dart';
import '../models/progress.dart';
import '../models/question.dart';
import 'badges.dart';
import 'leveling.dart';
import 'mastery_engine.dart';
import 'review_engine.dart';
import 'rewards_service.dart';
import 'streak_engine.dart';

/// One answered question within a lesson attempt.
class AnswerResult {
  const AnswerResult({
    required this.question,
    required this.correct,
    this.isReview = false,
    this.responseMs = 0,
  });

  final Question question;
  final bool correct;
  final bool isReview;
  final int responseMs;
}

/// Summary returned to the UI after a lesson is applied to progress.
class LessonOutcome {
  const LessonOutcome({
    required this.xpGained,
    required this.correct,
    required this.total,
    required this.stars,
    required this.leveledUp,
    required this.oldLevel,
    required this.newLevel,
    required this.currentStreak,
    required this.streakExtended,
    required this.streakReset,
    required this.dailyGoalMet,
    required this.dailyGoalJustMet,
    required this.newBadges,
    this.chestEarned = false,
    this.freezesUsed = 0,
    this.xpBoosted = false,
    this.petXpGained = 0,
    this.petLevelUps = const {},
  });

  final int xpGained;
  final int correct;
  final int total;
  final int stars;
  final bool leveledUp;
  final int oldLevel;
  final int newLevel;
  final int currentStreak;
  final bool streakExtended;
  final bool streakReset;
  final bool dailyGoalMet;
  final bool dailyGoalJustMet;
  final List<BadgeDef> newBadges;
  final bool chestEarned; // daily goal hit -> a chest is waiting to open
  final int freezesUsed; // streak freezes spent to survive missed days
  final bool xpBoosted; // an XP boost multiplied today's earnings
  final int petXpGained; // companion XP granted to equipped pets
  final Map<String, int> petLevelUps; // pet name -> new level

  double get accuracy => total == 0 ? 0 : correct / total;
}

/// Applies a finished lesson attempt to the persisted progress state.
class GameService {
  const GameService({
    this.xp = const XpEngine(),
    this.level = const LevelEngine(),
    this.streak = const StreakEngine(),
    this.mastery = const MasteryEngine(),
    this.review = const ReviewEngine(),
    this.rewards = const RewardsService(),
  });

  final XpEngine xp;
  final LevelEngine level;
  final StreakEngine streak;
  final MasteryEngine mastery;
  final ReviewEngine review;
  final RewardsService rewards;

  static int starsForAccuracy(double accuracy) {
    if (accuracy >= 0.999) return 3;
    if (accuracy >= 0.8) return 2;
    if (accuracy >= 0.6) return 1;
    return 0;
  }

  /// Apply a finished practice set with no associated lesson (e.g. review mode).
  LessonOutcome applyPracticeResult({
    required AppProgress progress,
    required UserProfile profile,
    required List<AnswerResult> results,
    required ContentBundle bundle,
    AvatarCatalog? catalog,
    DateTime? now,
  }) => applyLessonResult(
    progress: progress,
    profile: profile,
    lesson: null,
    results: results,
    bundle: bundle,
    catalog: catalog,
    now: now,
  );

  /// Pays for a scored free-response task: a fixed amount of XP, which counts
  /// toward the level, the daily goal and the streak like any other. There
  /// are no graded answers, so mastery and review are untouched.
  LessonOutcome applyFreeResponse({
    required AppProgress progress,
    required UserProfile profile,
    required ContentBundle bundle,
    DateTime? now,
  }) => applyLessonResult(
    progress: progress,
    profile: profile,
    lesson: null,
    results: const [],
    bundle: bundle,
    now: now,
    extraXp: xp.freeResponseXp,
  );

  LessonOutcome applyLessonResult({
    required AppProgress progress,
    required UserProfile profile,
    required Lesson? lesson,
    required List<AnswerResult> results,
    required ContentBundle bundle,
    AvatarCatalog? catalog,
    DateTime? now,
    int extraXp = 0,
  }) {
    final today = now ?? DateTime.now();
    final todayKey = dayKey(today);
    final correctCount = results.where((r) => r.correct).length;
    final total = results.length;
    final accuracy = total == 0 ? 0.0 : correctCount / total;
    final stars = starsForAccuracy(accuracy);

    // --- XP ---
    var gained = extraXp;
    for (final r in results) {
      gained += xp.xpForAnswer(
        correct: r.correct,
        difficulty: r.question.difficulty,
        isReview: r.isReview,
      );
    }
    if (total > 0) {
      gained += xp.lessonCompletionBonus;
      if (correctCount == total) gained += xp.perfectLessonBonus;
    }

    final g = progress.game;

    // --- XP boost (active for a single granted day) ---
    final xpBoosted = gained > 0 && g.boostActiveOn(todayKey);
    if (xpBoosted) gained = (gained * g.xpBoostMultiplier).round();

    final oldLevel = level.levelForXp(g.totalXp);
    g.totalXp += gained;
    final newLevel = level.levelForXp(g.totalXp);

    // --- Streak (banked freezes can bridge missed days) ---
    final sr = streak.registerActivity(
      lastActiveDay: g.lastActiveDay,
      currentStreak: g.currentStreak,
      longestStreak: g.longestStreak,
      today: today,
      streakFreezes: g.streakFreezes,
    );
    g.currentStreak = sr.currentStreak;
    g.longestStreak = sr.longestStreak;
    g.lastActiveDay = sr.lastActiveDay;
    g.streakFreezes -= sr.freezesUsed;

    // --- Daily goal ---
    if (g.dailyDay != todayKey) {
      g.dailyDay = todayKey;
      g.dailyXp = 0;
    }
    final goalBefore = g.dailyXp >= profile.dailyGoalXp;
    g.dailyXp += gained;
    final goalAfter = g.dailyXp >= profile.dailyGoalXp;
    // Meeting the daily goal grants exactly one chest, the first time per day.
    final chestEarned = goalAfter && !goalBefore;
    if (chestEarned) g.unopenedChests += 1;

    // --- Lesson progress (skipped for review/practice with no lesson) ---
    if (lesson != null) {
      final lp = progress.lessonProgress(lesson.id);
      lp.completed = true;
      lp.timesCompleted += 1;
      // A content update can change a lesson's length; a best score from a
      // different length is not comparable, so it starts over.
      if (lp.total != total) lp.bestCorrect = 0;
      lp.total = total;
      if (correctCount > lp.bestCorrect) lp.bestCorrect = correctCount;
      if (stars > lp.stars) lp.stars = stars;
      lp.lastCompletedDay = todayKey;
    }

    // --- Daily history (for the progress dashboard) ---
    progress.recordDay(
      todayKey,
      xp: gained,
      answered: total,
      correct: correctCount,
    );

    // --- Per-question stats, mastery, review ---
    for (final r in results) {
      final q = r.question;
      final stat = progress.questionStats.putIfAbsent(
        q.id,
        () => QuestionStat(questionId: q.id),
      );
      stat.attempts += 1;
      if (r.correct) stat.correct += 1;
      stat.lastCorrect = r.correct;
      stat.totalResponseMs += r.responseMs;

      final m = progress.mastery(masteryKeyFor(q));
      m.mastery = mastery.update(
        current: m.mastery,
        correct: r.correct,
        difficulty: q.difficulty,
        isReview: r.isReview,
      );
      m.notePracticed(todayKey);

      review.onAnswered(
        progress: progress,
        question: q,
        correct: r.correct,
        now: today,
      );
    }

    // --- Pet companions: equipped pets level up alongside the learner ---
    var petXpGained = 0;
    final petLevelUps = <String, int>{};
    if (catalog != null &&
        total > 0 &&
        rewards.equippedPets(g, catalog).isNotEmpty) {
      petXpGained = RewardsService.petEngine.xpForSession(
        correct: correctCount,
        total: total,
      );
      rewards.grantPetXp(g, catalog, petXpGained).forEach((lineId, level) {
        final pet = rewards.highestOwnedStage(g, catalog, lineId);
        petLevelUps[pet?.name ?? lineId] = level;
      });
    }

    // --- Badges ---
    final newBadgeIds = Badges.evaluateAndGrant(progress, bundle);
    final newBadges = newBadgeIds
        .map(Badges.byId)
        .whereType<BadgeDef>()
        .toList();

    return LessonOutcome(
      xpGained: gained,
      correct: correctCount,
      total: total,
      stars: stars,
      leveledUp: newLevel > oldLevel,
      oldLevel: oldLevel,
      newLevel: newLevel,
      currentStreak: g.currentStreak,
      streakExtended: sr.extended,
      streakReset: sr.reset,
      dailyGoalMet: goalAfter,
      dailyGoalJustMet: chestEarned,
      newBadges: newBadges,
      chestEarned: chestEarned,
      freezesUsed: sr.freezesUsed,
      xpBoosted: xpBoosted,
      petXpGained: petXpGained,
      petLevelUps: petLevelUps,
    );
  }

  /// Difficulties helper for callers that precompute XP previews.
  List<Difficulty> difficultiesOf(List<Question> qs) =>
      qs.map((q) => q.difficulty).toList();
}
