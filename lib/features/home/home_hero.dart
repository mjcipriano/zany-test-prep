import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';

/// Home's headline panel: streak, XP and level pills over today's goal and
/// the progress toward the next level.
class HomeHero extends StatelessWidget {
  const HomeHero({
    super.key,
    required this.level,
    required this.xp,
    required this.xpIntoLevel,
    required this.xpForNext,
    required this.streak,
    required this.dailyXp,
    required this.goalXp,
  });

  final int level;
  final int xp;
  final int xpIntoLevel;
  final int xpForNext;
  final int streak;
  final int dailyXp;
  final int goalXp;

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.of(context);
    final on = colors.onHero;
    final label = Theme.of(context).textTheme.labelLarge?.copyWith(color: on);
    final goalMet = goalXp > 0 && dailyXp >= goalXp;
    return HeroPanel(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _StatPills(
            pills: [
              StatPill(
                icon: Icons.local_fire_department_rounded,
                value: '$streak',
                color: AppTheme.streak,
                onColor: on,
                semanticLabel: '$streak day streak',
              ),
              StatPill(
                icon: Icons.bolt_rounded,
                value: '$xp XP',
                color: AppTheme.xpGold,
                onColor: on,
                semanticLabel: '$xp total XP',
              ),
            ],
            trailing: StatPill(
              icon: Icons.military_tech_rounded,
              value: 'Lvl $level',
              color: on,
              onColor: on,
              semanticLabel: 'Level $level',
            ),
          ),
          Gap.m,
          Row(
            children: [
              if (goalMet) ...[
                const Icon(
                  Icons.check_circle_rounded,
                  size: 18,
                  color: AppTheme.xpGold,
                ),
                const SizedBox(width: 6),
              ],
              Expanded(child: Text('Daily goal', style: label)),
              const SizedBox(width: 8),
              Text('$dailyXp / $goalXp XP', style: label),
            ],
          ),
          const SizedBox(height: 6),
          ProgressBar(
            value: goalXp == 0 ? 0 : dailyXp / goalXp,
            color: AppTheme.xpGold,
            trackColor: colors.heroInset,
            height: 16,
            semanticLabel: 'Daily goal',
            semanticValue: '$dailyXp of $goalXp XP',
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Icon(Icons.military_tech_rounded, size: 16, color: on),
              const SizedBox(width: 6),
              Expanded(
                child: ProgressBar(
                  value: xpForNext == 0 ? 0 : xpIntoLevel / xpForNext,
                  color: on,
                  trackColor: colors.heroInset,
                  height: 8,
                  semanticLabel: 'Progress to level ${level + 1}',
                  semanticValue: '$xpIntoLevel of $xpForNext XP',
                ),
              ),
              const SizedBox(width: 8),
              ExcludeSemantics(
                child: Text(
                  '$xpIntoLevel/$xpForNext',
                  style: Theme.of(
                    context,
                  ).textTheme.bodySmall?.copyWith(color: on),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

/// The hero's pills: [pills] on the left and [trailing] on the right. When
/// they no longer fit on one line (large text, narrow phones) they wrap
/// instead, each pill keeping the full width so no value is cut short.
class _StatPills extends StatelessWidget {
  const _StatPills({required this.pills, required this.trailing});
  final List<Widget> pills;
  final Widget trailing;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      alignment: WrapAlignment.spaceBetween,
      spacing: 8,
      runSpacing: 8,
      children: [
        Wrap(spacing: 8, runSpacing: 8, children: pills),
        trailing,
      ],
    );
  }
}
