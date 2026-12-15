import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../domain/models/exam.dart';

/// Makes the Home title a button: tapping it drops down the list of exams,
/// grouped as in onboarding, with the current one ticked. Picking another
/// exam calls [onPicked] with its id.
class ExamSwitcher extends StatelessWidget {
  const ExamSwitcher({
    super.key,
    required this.exams,
    required this.currentId,
    required this.onPicked,
    required this.child,
  });

  final List<ExamInfo> exams;
  final String currentId;
  final ValueChanged<String> onPicked;

  /// The title the menu hangs from.
  final Widget child;

  @override
  Widget build(BuildContext context) {
    // The list hangs below the title and scrolls inside the space under it,
    // so the title it came from stays in view.
    final media = MediaQuery.of(context);
    final room =
        media.size.height - media.padding.vertical - kToolbarHeight - 24;
    return Semantics(
      button: true,
      child: PopupMenuButton<String>(
        key: const Key('home-exam-switcher'),
        tooltip: 'Switch exam',
        position: PopupMenuPosition.under,
        constraints: BoxConstraints(
          minWidth: 264,
          maxWidth: 320,
          maxHeight: math.max(240, room),
        ),
        onSelected: (id) {
          if (id != currentId) onPicked(id);
        },
        itemBuilder: (context) => [
          for (final (group, members) in ExamInfo.grouped(exams)) ...[
            if (group.isNotEmpty) _GroupHeader(group),
            for (final exam in members)
              PopupMenuItem<String>(
                key: Key('exam-option-${exam.id}'),
                value: exam.id,
                child: _ExamRow(exam: exam, selected: exam.id == currentId),
              ),
          ],
        ],
        // The title is short; the button is as tall as a finger needs.
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 48, minWidth: 48),
          child: Align(
            alignment: Alignment.centerLeft,
            widthFactor: 1,
            child: child,
          ),
        ),
      ),
    );
  }
}

class _ExamRow extends StatelessWidget {
  const _ExamRow({required this.exam, required this.selected});

  final ExamInfo exam;
  final bool selected;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final scheme = theme.colorScheme;
    return Semantics(
      selected: selected,
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: Row(
          children: [
            Icon(
              selected ? Icons.check_circle_rounded : Icons.circle_outlined,
              size: 20,
              color: selected ? scheme.primary : scheme.outline,
            ),
            Gap.s,
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    exam.name,
                    style: TextStyle(
                      fontWeight: FontWeight.w700,
                      color: selected ? scheme.primary : scheme.onSurface,
                    ),
                  ),
                  if (exam.tagline.isNotEmpty)
                    Text(
                      exam.tagline,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: scheme.onSurfaceVariant,
                      ),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// A heading above a run of exams ("AP Math & Science"); not selectable.
class _GroupHeader extends PopupMenuEntry<String> {
  const _GroupHeader(this.label);

  final String label;

  @override
  double get height => 36;

  @override
  bool represents(String? value) => false;

  @override
  State<_GroupHeader> createState() => _GroupHeaderState();
}

class _GroupHeaderState extends State<_GroupHeader> {
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
      child: Semantics(
        header: true,
        child: Text(
          widget.label,
          style: theme.textTheme.labelLarge?.copyWith(
            color: theme.colorScheme.onSurfaceVariant,
          ),
        ),
      ),
    );
  }
}
