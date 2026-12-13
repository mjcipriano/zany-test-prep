import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/feedback_effects.dart';
import '../../design/ledge_border.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/content_bundle.dart';
import '../../domain/models/lesson.dart';
import '../../domain/models/progress.dart';
import '../../domain/services/unlock_engine.dart';
import '../lessons/lesson_resume_badge.dart';
import 'skill_icons.dart';

/// A skill and its lessons (usually Easy, Medium and Hard), in path order.
class SkillUnit {
  const SkillUnit({required this.skillId, required this.lessons});
  final String skillId;
  final List<Lesson> lessons;
}

/// Groups a domain's [lessons] into units: each run of consecutive lessons
/// that teach the same skill.
List<SkillUnit> groupIntoUnits(List<Lesson> lessons) {
  final units = <SkillUnit>[];
  for (final lesson in lessons) {
    if (units.isNotEmpty && units.last.skillId == lesson.skill) {
      units.last.lessons.add(lesson);
    } else {
      units.add(SkillUnit(skillId: lesson.skill, lessons: [lesson]));
    }
  }
  return units;
}

/// For each unit, the name of the section (a course's unit, e.g. "Unit 3 ·
/// Differential Equations") to print above it, or null. Headings appear only
/// for exams that ask for them ([Exam.unitHeadings]: the AP courses, whose
/// sections are the course's units) and only when the path runs through two
/// or more sections in turn, each one contiguous.
List<String?> sectionHeadings(ContentBundle bundle, List<SkillUnit> units) {
  final none = List<String?>.filled(units.length, null);
  if (!bundle.exam.unitHeadings) return none;
  final nameOf = <String, String>{
    for (final d in bundle.skillMap.domains)
      for (final s in d.sections)
        for (final sk in s.skills) sk.id: s.name,
  };
  final names = [for (final u in units) nameOf[u.skillId]];
  final out = <String?>[];
  final seen = <String>{};
  for (final (i, name) in names.indexed) {
    if (name == null) return none;
    final starts = i == 0 || names[i - 1] != name;
    if (starts && !seen.add(name)) return none; // a section resumes later
    out.add(starts ? name : null);
  }
  return seen.length < 2 ? none : out;
}

/// A section's name above its skill cards (see [sectionHeadings]).
class SectionHeading extends StatelessWidget {
  const SectionHeading(this.name, {super.key});
  final String name;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(4, 8, 4, 6),
      child: Semantics(
        header: true,
        child: Text(
          name,
          style: Theme.of(context).textTheme.labelLarge?.copyWith(
            color: Theme.of(context).colorScheme.onSurfaceVariant,
          ),
        ),
      ),
    );
  }
}

/// A domain's heading on the path, with how many of its lessons are done.
class DomainHeader extends StatelessWidget {
  const DomainHeader({
    super.key,
    required this.title,
    required this.color,
    required this.completed,
    required this.total,
  });

  final String title;
  final Color color;
  final int completed;
  final int total;

  @override
  Widget build(BuildContext context) {
    return SectionLabel(
      title,
      color: color,
      trailing: Semantics(
        label: '$completed of $total lessons done',
        excludeSemantics: true,
        child: Text(
          '$completed/$total',
          style: Theme.of(context).textTheme.labelLarge?.copyWith(
            color: Theme.of(context).colorScheme.onSurfaceVariant,
          ),
        ),
      ),
    );
  }
}

/// One skill on the path: its name, how far along it is, and a button per
/// level. The card as a whole opens the level to play next.
class SkillUnitCard extends StatelessWidget {
  const SkillUnitCard({
    super.key,
    required this.unit,
    required this.bundle,
    required this.progress,
    required this.color,
    this.unlock = const UnlockEngine(),
  });

  final SkillUnit unit;
  final ContentBundle bundle;
  final AppProgress progress;
  final Color color;
  final UnlockEngine unlock;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final lessons = unit.lessons;
    final done = lessons.where((l) => progress.isLessonCompleted(l.id)).length;
    // Level buttons sit side by side until large text needs the full width.
    final stacked = MediaQuery.textScalerOf(context).scale(10) > 13;
    final buttons = [
      for (final lesson in lessons)
        _LevelButton(
          lesson: lesson,
          color: color,
          unlocked: unlock.isUnlocked(lesson, progress),
          completed: progress.isLessonCompleted(lesson.id),
          stars: progress.lessons[lesson.id]?.stars ?? 0,
        ),
    ];
    // Tapping the card itself opens the level to play next: the first one
    // that is unlocked and not yet completed, else the last unlocked one.
    final open = lessons.where((l) => unlock.isUnlocked(l, progress));
    final next =
        open.where((l) => !progress.isLessonCompleted(l.id)).firstOrNull ??
        open.lastOrNull;
    return AppCard(
      padding: const EdgeInsets.all(14),
      onTap: next == null ? null : () => context.push('/lesson/${next.id}'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              _UnitRing(
                done: done,
                total: lessons.length,
                color: color,
                icon: skillIcon(
                  unit.skillId,
                  lessons.isEmpty ? '' : lessons.first.domain,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      bundle.skillName(unit.skillId),
                      style: const TextStyle(
                        fontFamily: AppTheme.displayFont,
                        fontWeight: FontWeight.w600,
                        fontSize: 17,
                        height: 1.2,
                      ),
                    ),
                    Text(
                      '$done of ${lessons.length} levels done',
                      style: Theme.of(context).textTheme.bodySmall?.copyWith(
                        color: scheme.onSurfaceVariant,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          if (stacked)
            for (final (i, b) in buttons.indexed) ...[if (i > 0) Gap.s, b]
          else
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                for (final (i, b) in buttons.indexed) ...[
                  if (i > 0) Gap.s,
                  Expanded(child: b),
                ],
              ],
            ),
          for (final lesson in lessons) LessonResumeBadge(lesson: lesson),
        ],
      ),
    );
  }
}

/// A lesson on the path, shown as its level: locked, ready to play, or done
/// with its stars.
class _LevelButton extends ConsumerWidget {
  const _LevelButton({
    required this.lesson,
    required this.color,
    required this.unlocked,
    required this.completed,
    required this.stars,
  });

  final Lesson lesson;
  final Color color;
  final bool unlocked;
  final bool completed;
  final int stars;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final scheme = Theme.of(context).colorScheme;
    final colors = AppColors.of(context);
    final Color bg;
    final Color fg;
    final IconData icon;
    final String state;
    if (!unlocked) {
      bg = scheme.surfaceContainerHighest;
      fg = scheme.onSurfaceVariant;
      icon = Icons.lock_rounded;
      state = 'Locked';
    } else if (completed) {
      // Darkened just enough for the white label to read on it.
      bg = colors.fillFor(color);
      fg = Colors.white;
      icon = Icons.check_rounded;
      state = 'Completed, $stars of 3 stars';
    } else {
      // Ready to play: a white key outlined in the path colour.
      bg = colors.card;
      fg = colors.textOn(color);
      icon = Icons.play_arrow_rounded;
      state = 'Not started';
    }
    final ready = unlocked && !completed;
    final onTap = unlocked
        ? () {
            ref.read(feedbackProvider).select();
            context.push('/lesson/${lesson.id}');
          }
        : null;
    return Semantics(
      container: true,
      button: true,
      enabled: unlocked,
      label: '${lesson.title}, $state',
      excludeSemantics: true,
      onTap: onTap,
      child: PressScale(
        enabled: unlocked,
        child: Material(
          key: ValueKey('lesson-${lesson.id}'),
          color: bg,
          clipBehavior: Clip.antiAlias,
          shape: LedgeBorder(
            side: ready ? BorderSide(color: fg, width: 2) : BorderSide.none,
            borderRadius: BorderRadius.circular(14),
            ledge: unlocked ? 3 : 0,
            ledgeColor: ready ? fg : const Color(0x24000000),
          ),
          child: InkWell(
            onTap: onTap,
            child: ConstrainedBox(
              constraints: const BoxConstraints(minHeight: 56),
              child: Padding(
                padding: const EdgeInsets.fromLTRB(8, 8, 8, 10),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(icon, size: 18, color: fg),
                          const SizedBox(width: 4),
                          Text(
                            lesson.difficulty.label,
                            maxLines: 1,
                            style: TextStyle(
                              fontFamily: AppTheme.displayFont,
                              fontWeight: FontWeight.w600,
                              fontSize: 15,
                              color: fg,
                            ),
                          ),
                        ],
                      ),
                    ),
                    if (completed) ...[
                      const SizedBox(height: 2),
                      _Stars(stars: stars),
                    ],
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// How much of a skill is done, as a ring around its icon (a check once
/// every level is complete).
class _UnitRing extends StatelessWidget {
  const _UnitRing({
    required this.done,
    required this.total,
    required this.color,
    required this.icon,
  });

  final int done;
  final int total;
  final Color color;

  /// The subject icon shown until every level is done.
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final colors = AppColors.of(context);
    final allDone = total > 0 && done >= total;
    final accent = colors.textOn(color, minRatio: 3);
    return SizedBox.square(
      dimension: 44,
      child: CustomPaint(
        painter: _RingPainter(
          progress: total == 0 ? 0 : done / total,
          color: accent,
          track: scheme.surfaceContainerHighest,
        ),
        child: Center(
          child: Container(
            width: 30,
            height: 30,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: allDone
                  ? colors.fillFor(color)
                  : color.withValues(alpha: AppColors.tintAlpha),
            ),
            child: Icon(
              allDone ? Icons.check_rounded : icon,
              size: 18,
              color: allDone ? Colors.white : accent,
            ),
          ),
        ),
      ),
    );
  }
}

class _RingPainter extends CustomPainter {
  const _RingPainter({
    required this.progress,
    required this.color,
    required this.track,
  });

  final double progress;
  final Color color;
  final Color track;

  @override
  void paint(Canvas canvas, Size size) {
    const stroke = 4.0;
    final rect = (Offset.zero & size).deflate(stroke / 2);
    final paint = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke
      ..strokeCap = StrokeCap.round;
    canvas.drawArc(rect, 0, 2 * math.pi, false, paint..color = track);
    if (progress > 0) {
      canvas.drawArc(
        rect,
        -math.pi / 2,
        2 * math.pi * progress.clamp(0.0, 1.0),
        false,
        paint..color = color,
      );
    }
  }

  @override
  bool shouldRepaint(_RingPainter old) =>
      old.progress != progress || old.color != color || old.track != track;
}

/// A completed level's stars, drawn for a solid colour fill.
class _Stars extends StatelessWidget {
  const _Stars({required this.stars});
  final int stars;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (var i = 0; i < 3; i++)
          Icon(
            i < stars ? Icons.star_rounded : Icons.star_outline_rounded,
            size: 16,
            color: i < stars ? AppTheme.xpGold : const Color(0x99FFFFFF),
          ),
      ],
    );
  }
}
