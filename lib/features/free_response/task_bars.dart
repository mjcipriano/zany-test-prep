import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/progress.dart';
import 'practice_clock.dart';

/// The strip under the app bar: the optional clock, and a way back to the
/// sources from anywhere in the task.
class TaskToolbar extends StatelessWidget {
  const TaskToolbar({
    super.key,
    required this.clock,
    required this.minutes,
    required this.onSources,
  });

  /// Null hides the clock (the scoring guide is open).
  final PracticeClock? clock;
  final int minutes;

  /// Null when the task has no sources.
  final VoidCallback? onSources;

  @override
  Widget build(BuildContext context) {
    final clock = this.clock;
    return Material(
      color: Theme.of(context).colorScheme.surfaceContainer,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
        child: Row(
          children: [
            Expanded(
              child: clock == null
                  ? const SizedBox.shrink()
                  : Align(
                      alignment: Alignment.centerLeft,
                      child: _ClockButton(clock: clock, minutes: minutes),
                    ),
            ),
            if (onSources != null)
              TextButton.icon(
                onPressed: onSources,
                icon: const Icon(Icons.menu_book_rounded, size: 20),
                label: const Text('Sources'),
              ),
          ],
        ),
      ),
    );
  }
}

/// Starts and pauses the clock and shows it against the suggested time. Past
/// that time it keeps counting and says by how much.
class _ClockButton extends StatelessWidget {
  const _ClockButton({required this.clock, required this.minutes});

  final PracticeClock clock;
  final int minutes;

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: clock,
      builder: (context, _) {
        final seconds = clock.seconds;
        final over = seconds - minutes * 60;
        final fresh = seconds == 0 && !clock.running;
        final String text;
        if (fresh) {
          text = 'Start clock • $minutes min';
        } else if (over > 0) {
          text = '${clockText(seconds)} • ${clockText(over)} over';
        } else {
          text = '${clockText(seconds)} of $minutes min';
        }
        // Whole minutes for a screen reader, not a new label every second.
        final action = clock.running
            ? 'Pause the clock'
            : (fresh ? 'Start the clock' : 'Resume the clock');
        final used = 'About ${seconds ~/ 60} of $minutes minutes used';
        final toggle = clock.running ? clock.pause : clock.start;
        return Semantics(
          key: const Key('frq-clock'),
          container: true,
          button: true,
          label: fresh ? '$action, $minutes minutes suggested' : action,
          value: fresh ? null : used,
          excludeSemantics: true,
          onTap: toggle,
          child: TextButton.icon(
            onPressed: toggle,
            style: over > 0
                ? TextButton.styleFrom(
                    foregroundColor: AppColors.of(context).incorrect,
                  )
                : null,
            icon: Icon(
              clock.running ? Icons.pause_rounded : Icons.play_arrow_rounded,
            ),
            label: FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(
                text,
                maxLines: 1,
                style: const TextStyle(
                  fontFeatures: [FontFeature.tabularFigures()],
                ),
              ),
            ),
          ),
        );
      },
    );
  }
}

/// The bar under the scoring guide: the running total and Save.
class ScoreBar extends StatelessWidget {
  const ScoreBar({
    super.key,
    required this.earned,
    required this.points,
    required this.previous,
    required this.saved,
    required this.onSave,
    required this.onDone,
  });

  final int earned;
  final int points;

  /// The scores saved before, if any.
  final FreeResponseScore? previous;

  /// Whether the total shown is already saved.
  final bool saved;

  /// Null while a save is under way.
  final VoidCallback? onSave;
  final VoidCallback onDone;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final previous = this.previous;
    return Material(
      color: scheme.surfaceContainer,
      child: SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 10, 20, 12),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Wrap(
                alignment: WrapAlignment.spaceBetween,
                crossAxisAlignment: WrapCrossAlignment.center,
                spacing: 12,
                children: [
                  Semantics(
                    liveRegion: true,
                    child: Text(
                      '$earned of $points points',
                      key: const Key('frq-total'),
                      style: const TextStyle(
                        fontFamily: AppTheme.displayFont,
                        fontWeight: FontWeight.w700,
                        fontSize: 20,
                      ),
                    ),
                  ),
                  if (previous != null)
                    Text(
                      'Best ${previous.best} • last ${previous.last}',
                      style: TextStyle(color: scheme.onSurfaceVariant),
                    ),
                ],
              ),
              Gap.s,
              ProgressBar(
                value: points == 0 ? 0 : earned / points,
                height: 10,
                semanticLabel: 'Points earned',
                semanticValue: '$earned of $points',
              ),
              const SizedBox(height: 10),
              FilledButton(
                key: const Key('frq-save'),
                onPressed: saved ? onDone : onSave,
                child: Text(saved ? 'Done' : 'Save score'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
