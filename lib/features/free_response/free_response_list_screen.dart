import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/app_controller.dart';
import '../../app/free_response_controller.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/free_response.dart';
import '../../domain/models/free_response_draft.dart';
import '../../domain/models/progress.dart';

/// The exam's free-response tasks, grouped by kind, each with its time, its
/// points and the student's best score so far.
class FreeResponseListScreen extends ConsumerWidget {
  const FreeResponseListScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final data = ref.watch(appControllerProvider).valueOrNull;
    if (data == null) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    final bundle = data.bundle;
    final examId = bundle.exam.id;
    final drafts =
        ref.watch(freeResponseDraftsProvider).valueOrNull ??
        const FreeResponseDrafts();
    final groups = tasksByKind(bundle.freeResponse);
    return Scaffold(
      appBar: AppBar(title: const Text('Free response')),
      body: groups.isEmpty
          ? const _NoTasks()
          : ListView(
              padding: kPagePadding,
              children: [
                const Text(
                  'Write a full response here or on paper, then open the '
                  'scoring guide and mark your own work. These tasks are '
                  'original practice written for this app, not released exam '
                  'questions.',
                  style: TextStyle(height: 1.4),
                ),
                Gap.s,
                for (final group in groups.entries) ...[
                  SectionLabel(group.key),
                  for (final task in group.value)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: _TaskCard(
                        task: task,
                        skill: bundle.skillName(task.skill),
                        score: data.progress.freeResponseScore(examId, task.id),
                        draft: drafts.get(examId, task.id),
                      ),
                    ),
                ],
              ],
            ),
    );
  }
}

class _NoTasks extends StatelessWidget {
  const _NoTasks();

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: Padding(
        padding: EdgeInsets.all(24),
        child: Text(
          'There are no free-response tasks for this exam yet.',
          textAlign: TextAlign.center,
        ),
      ),
    );
  }
}

class _TaskCard extends StatelessWidget {
  const _TaskCard({
    required this.task,
    required this.skill,
    required this.score,
    required this.draft,
  });

  final FreeResponseTask task;
  final String skill;
  final FreeResponseScore? score;
  final FreeResponseDraft? draft;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final colors = AppColors.of(context);
    final quiet = TextStyle(color: scheme.onSurfaceVariant);
    final score = this.score;
    final draft = this.draft;
    return AppCard(
      key: Key('frq-task-${task.id}'),
      onTap: () => context.push('/free-response/${task.id}'),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  task.title,
                  style: const TextStyle(
                    fontFamily: AppTheme.displayFont,
                    fontWeight: FontWeight.w600,
                    fontSize: 18,
                    height: 1.2,
                  ),
                ),
                Gap.xs,
                if (skill.isNotEmpty) Text(skill, style: quiet),
                Text(
                  '${task.minutes} min • ${pointsText(task.points)}',
                  style: quiet,
                ),
                if (score != null)
                  _Mark(
                    icon: Icons.star_rounded,
                    color: colors.textOn(AppTheme.xpGold),
                    text: 'Best ${score.best} of ${score.total}',
                  ),
                if (draft != null && !draft.saved)
                  _Mark(
                    icon: Icons.edit_rounded,
                    color: scheme.primary,
                    text: draft.scoring ? 'Not scored yet' : 'In progress',
                  ),
              ],
            ),
          ),
          Gap.s,
          Icon(Icons.chevron_right_rounded, color: scheme.onSurfaceVariant),
        ],
      ),
    );
  }
}

/// A line on a task card: the best score, or that a draft is waiting.
class _Mark extends StatelessWidget {
  const _Mark({required this.icon, required this.color, required this.text});

  final IconData icon;
  final Color color;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(top: 6),
      child: Row(
        children: [
          Icon(icon, size: 18, color: color),
          const SizedBox(width: 4),
          Flexible(
            child: Text(
              text,
              style: TextStyle(
                fontFamily: AppTheme.displayFont,
                fontWeight: FontWeight.w600,
                color: color,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// "1 point", "6 points".
String pointsText(int points) => '$points point${points == 1 ? '' : 's'}';
