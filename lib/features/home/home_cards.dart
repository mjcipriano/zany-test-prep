import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/content_bundle.dart';
import '../../domain/models/lesson.dart';
import '../../domain/models/progress.dart';
import '../../domain/services/recommendation_engine.dart';

/// The "what next" card layout shared by Home's call-to-action cards: a
/// solid icon tile, an eyebrow line, a title and a detail line.
class _ActionCard extends StatelessWidget {
  const _ActionCard({
    super.key,
    required this.color,
    required this.onColor,
    required this.accent,
    required this.icon,
    required this.eyebrow,
    required this.title,
    required this.detail,
    required this.onTap,
  });

  final Color color;
  final Color onColor;
  final Color accent;
  final IconData icon;
  final String eyebrow;
  final String title;
  final Widget detail;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return AppCard(
      color: color,
      onTap: onTap,
      child: Row(
        children: [
          IconBadge(icon: icon, color: accent, size: 52, solid: true),
          Gap.m,
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(eyebrow, style: TextStyle(color: onColor)),
                Text(
                  title,
                  style: const TextStyle(
                    fontFamily: AppTheme.displayFont,
                    fontWeight: FontWeight.w600,
                    fontSize: 19,
                    height: 1.2,
                  ),
                ),
                const SizedBox(height: 2),
                DefaultTextStyle.merge(
                  style: TextStyle(color: onColor),
                  child: detail,
                ),
              ],
            ),
          ),
          Icon(Icons.chevron_right_rounded, color: onColor),
        ],
      ),
    );
  }
}

/// Offers the placement check until it has been taken or skipped.
class PlacementCard extends StatelessWidget {
  const PlacementCard({super.key, required this.onSkip});

  final VoidCallback onSkip;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AppCard(
      color: scheme.tertiaryContainer,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.explore_rounded, color: scheme.onTertiaryContainer),
              Gap.s,
              const Expanded(
                child: Text(
                  'Personalize your plan',
                  style: TextStyle(
                    fontFamily: AppTheme.displayFont,
                    fontWeight: FontWeight.w600,
                    fontSize: 18,
                  ),
                ),
              ),
            ],
          ),
          Gap.xs,
          const Text(
            'Take a 3-minute placement check so we can find your '
            'strengths and what to study first.',
          ),
          Gap.s,
          Row(
            children: [
              Expanded(
                child: FilledButton(
                  onPressed: () => context.push('/diagnostic'),
                  child: const Text('Take it'),
                ),
              ),
              Gap.s,
              TextButton(onPressed: onSkip, child: const Text('Skip')),
            ],
          ),
        ],
      ),
    );
  }
}

/// "Recommended for you": the [RecommendationEngine]'s single pick with a
/// one-line reason ("Weakest: Linear equations", "3 reviews due").
class RecommendedCard extends StatelessWidget {
  const RecommendedCard({
    super.key,
    required this.recommendation,
    required this.bundle,
  });

  final Recommendation recommendation;
  final ContentBundle bundle;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final r = recommendation;
    final (IconData icon, String title) = switch (r.kind) {
      RecommendationKind.review => (
        Icons.refresh_rounded,
        'Review your misses',
      ),
      RecommendationKind.lesson => (
        Icons.play_arrow_rounded,
        bundle.lesson(r.lessonId ?? '')?.title ?? 'Start a new skill',
      ),
      RecommendationKind.practice => (
        Icons.auto_awesome_rounded,
        'Smart practice',
      ),
    };
    final reasonIcon = switch (r.reason) {
      RecommendationReason.reviewsDue => Icons.history_rounded,
      RecommendationReason.weakest => Icons.trending_up_rounded,
      RecommendationReason.newSkill => Icons.fiber_new_rounded,
    };
    return _ActionCard(
      key: const Key('recommended-card'),
      color: scheme.secondaryContainer,
      onColor: scheme.onSecondaryContainer,
      accent: scheme.secondary,
      icon: icon,
      eyebrow: 'Recommended for you',
      title: title,
      onTap: () => context.push(r.route),
      detail: Row(
        children: [
          Icon(reasonIcon, size: 16, color: scheme.onSecondaryContainer),
          const SizedBox(width: 4),
          Flexible(
            child: Text(
              r.label,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }
}

/// The next lesson on the path (or, once everything is done, the weakest
/// one to replay).
class ContinueCard extends StatelessWidget {
  const ContinueCard({
    super.key,
    required this.lesson,
    required this.bundle,
    required this.done,
  });

  final Lesson lesson;
  final ContentBundle bundle;
  final bool done;

  /// "Algebra • ~8 min". Where the lesson is named after its skill (the AP
  /// courses), the subject is shown instead of the same words twice.
  String _detail() {
    final skill = bundle.skillName(lesson.skill);
    final context = lesson.title.startsWith(skill)
        ? bundle.domainName(lesson.domain)
        : skill;
    return '$context • ~${lesson.estimatedMinutes} min';
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return _ActionCard(
      color: scheme.primaryContainer,
      onColor: scheme.onPrimaryContainer,
      accent: AppTheme.seed,
      icon: done ? Icons.replay_rounded : Icons.play_arrow_rounded,
      eyebrow: done ? 'Keep practicing' : 'Continue learning',
      title: lesson.title,
      onTap: () => context.push('/lesson/${lesson.id}'),
      detail: Text(_detail()),
    );
  }
}

/// Opens the free-response tasks. Shown only when the exam has some.
class FreeResponseCard extends StatelessWidget {
  const FreeResponseCard({
    super.key,
    required this.bundle,
    required this.progress,
  });

  final ContentBundle bundle;
  final AppProgress progress;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final tasks = bundle.freeResponse;
    final scored = tasks
        .where((t) => progress.freeResponseScore(bundle.exam.id, t.id) != null)
        .length;
    final count = '${tasks.length} task${tasks.length == 1 ? '' : 's'}';
    return _ActionCard(
      key: const Key('free-response-card'),
      color: scheme.tertiaryContainer,
      onColor: scheme.onTertiaryContainer,
      accent: scheme.tertiary,
      icon: Icons.edit_note_rounded,
      eyebrow: 'Write, then score it yourself',
      title: 'Free response',
      onTap: () => context.push('/free-response'),
      detail: Text(scored == 0 ? count : '$count • $scored scored'),
    );
  }
}
