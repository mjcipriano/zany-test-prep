import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/free_response.dart';
import '../lessons/question_view.dart';
import 'free_response_list_screen.dart';
import 'task_sources.dart';

/// "Part A", or "Your response" for an essay, which has only one part.
String partName(FreeResponseTask task, FreeResponsePart part) {
  if (task.parts.length == 1) return 'Your response';
  return part.label.toLowerCase().startsWith('part')
      ? part.label
      : 'Part ${part.label}';
}

/// A part's name with its points on the right.
class _PartHeading extends StatelessWidget {
  const _PartHeading({required this.name, required this.points});

  final String name;
  final String points;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    const style = TextStyle(
      fontFamily: AppTheme.displayFont,
      fontWeight: FontWeight.w700,
      fontSize: 16,
    );
    return Row(
      children: [
        Expanded(
          child: Text(name, style: style.copyWith(color: scheme.primary)),
        ),
        Gap.s,
        Text(points, style: style.copyWith(color: scheme.onSurfaceVariant)),
      ],
    );
  }
}

/// One part while the student works: the prompt and a place to type.
class PartToAnswer extends StatelessWidget {
  const PartToAnswer({
    super.key,
    required this.task,
    required this.part,
    required this.controller,
  });

  final FreeResponseTask task;
  final FreeResponsePart part;
  final TextEditingController controller;

  @override
  Widget build(BuildContext context) {
    final name = partName(task, part);
    final essay = task.parts.length == 1;
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _PartHeading(
            name: essay ? 'Prompt' : name,
            points: pointsText(part.points),
          ),
          Gap.s,
          Text(
            part.prompt,
            style: const TextStyle(
              fontSize: 16.5,
              height: 1.4,
              fontWeight: FontWeight.w500,
            ),
          ),
          Gap.m,
          // Merged so the field has a name for a screen reader even when
          // the hint is gone.
          MergeSemantics(
            child: Semantics(
              label: essay ? name : '$name, your response',
              child: TextField(
                key: Key('frq-response-${part.label}'),
                controller: controller,
                keyboardType: TextInputType.multiline,
                textCapitalization: TextCapitalization.sentences,
                minLines: essay ? 8 : 3,
                maxLines: null,
                style: const TextStyle(fontSize: 16, height: 1.4),
                decoration: const InputDecoration(
                  hintText: 'Type here, or write on paper',
                  hintMaxLines: 3,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// One part beside its scoring guide: what the student wrote, a checkbox for
/// each row, and the model answer, closed until asked for.
class PartToScore extends StatelessWidget {
  const PartToScore({
    super.key,
    required this.task,
    required this.part,
    required this.response,
    required this.marks,
    required this.onMark,
    required this.answerOpen,
    required this.onToggleAnswer,
  });

  final FreeResponseTask task;
  final FreeResponsePart part;
  final String response;
  final Set<String> marks;

  /// Called with a row's mark when its box is tapped.
  final ValueChanged<String> onMark;
  final bool answerOpen;
  final VoidCallback onToggleAnswer;

  @override
  Widget build(BuildContext context) {
    final essay = task.parts.length == 1;
    final name = essay ? 'Prompt' : partName(task, part);
    final typed = response.trim();
    final card = AppCard(
      padding: EdgeInsets.zero,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                _PartHeading(
                  name: name,
                  points: '${part.earned(marks)} of ${part.points}',
                ),
                Gap.xs,
                Text(part.prompt, style: const TextStyle(height: 1.4)),
                Gap.m,
                _Response(text: typed),
              ],
            ),
          ),
          for (final (i, row) in part.rubric.indexed)
            _RubricTile(
              key: Key('frq-row-${part.mark(i)}'),
              row: row,
              ticked: marks.contains(part.mark(i)),
              onTap: () => onMark(part.mark(i)),
            ),
          if (part.hasAnswer) ...[
            const Divider(height: 1),
            DisclosureHeader(
              key: Key('frq-answer-${part.label}'),
              title: answerOpen ? 'Hide model answer' : 'Show model answer',
              open: answerOpen,
              onToggle: onToggleAnswer,
            ),
            if (answerOpen && part.answer.isNotEmpty)
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 0, 16, 14),
                child: Text(
                  part.answer,
                  style: const TextStyle(fontSize: 15.5, height: 1.5),
                ),
              ),
          ],
        ],
      ),
    );
    final drawn = part.answerStimulus;
    if (!answerOpen || drawn == null) return card;
    // Under the card, not in it: a graph needs the full width.
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        card,
        Gap.xs,
        StimulusView(stimulus: drawn),
      ],
    );
  }
}

/// A row of the scoring guide with its checkbox, which sits beside the first
/// line of the text however long the row is.
class _RubricTile extends StatelessWidget {
  const _RubricTile({
    super.key,
    required this.row,
    required this.ticked,
    required this.onTap,
  });

  final RubricRow row;
  final bool ticked;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return ListTileTheme(
      data: const ListTileThemeData(
        titleAlignment: ListTileTitleAlignment.top,
        horizontalTitleGap: 4,
        minVerticalPadding: 4,
        minTileHeight: 48,
      ),
      child: CheckboxListTile(
        value: ticked,
        onChanged: (_) => onTap(),
        controlAffinity: ListTileControlAffinity.leading,
        visualDensity: VisualDensity.compact,
        contentPadding: const EdgeInsets.only(left: 8, right: 16),
        title: Padding(
          padding: const EdgeInsets.only(top: 9),
          child: Text(
            row.text,
            style: const TextStyle(fontSize: 15.5, height: 1.35),
          ),
        ),
        subtitle: Padding(
          padding: const EdgeInsets.only(bottom: 6),
          child: Text(
            pointsText(row.points),
            style: TextStyle(
              fontFamily: AppTheme.displayFont,
              fontWeight: FontWeight.w600,
              color: Theme.of(context).colorScheme.onSurfaceVariant,
            ),
          ),
        ),
      ),
    );
  }
}

/// The student's own words for a part, or a note that there are none here.
class _Response extends StatelessWidget {
  const _Response({required this.text});

  final String text;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: scheme.surfaceContainer,
        borderRadius: BorderRadius.circular(14),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('You wrote', style: Theme.of(context).textTheme.labelLarge),
          Gap.xs,
          Text(
            text.isEmpty
                ? 'Nothing typed here. If you wrote on paper, mark that.'
                : text,
            style: TextStyle(
              fontSize: 15.5,
              height: 1.45,
              color: text.isEmpty ? scheme.onSurfaceVariant : null,
            ),
          ),
        ],
      ),
    );
  }
}
