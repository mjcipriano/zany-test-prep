import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/question.dart';
import '../../domain/models/safe_json.dart';
import '../lessons/passage_panel.dart';
import '../lessons/question_view.dart';

/// A task's sources. A set of many documents becomes a list of titles that
/// open one at a time, so that seven of them stay findable on a phone;
/// anything smaller is drawn as it is above a question.
class TaskSources extends StatefulWidget {
  const TaskSources({super.key, required this.stimulus, required this.open});

  final Stimulus stimulus;

  /// Indices of the open documents. The screen owns the set and this widget
  /// changes it in place, so the same documents are open in the task, in the
  /// sources sheet, and after scrolling away and back.
  final Set<int> open;

  /// Sets with more pieces than this are listed by title.
  static const maxStacked = 3;

  static bool isList(Stimulus stimulus) =>
      stimulus.isSet && stimulus.parts.length > maxStacked;

  @override
  State<TaskSources> createState() => _TaskSourcesState();
}

class _TaskSourcesState extends State<TaskSources> {
  void _toggle(int i) => setState(() {
    if (!widget.open.remove(i)) widget.open.add(i);
  });

  void _toggleAll(bool open) => setState(() {
    widget.open.clear();
    if (open) {
      widget.open.addAll([
        for (var i = 0; i < widget.stimulus.parts.length; i++) i,
      ]);
    }
  });

  @override
  Widget build(BuildContext context) {
    final stimulus = widget.stimulus;
    if (!TaskSources.isList(stimulus)) return StimulusView(stimulus: stimulus);
    final parts = stimulus.parts;
    final allOpen = widget.open.length == parts.length;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                '${parts.length} sources. Tap one to read it.',
                style: TextStyle(
                  color: Theme.of(context).colorScheme.onSurfaceVariant,
                ),
              ),
            ),
            TextButton(
              onPressed: () => _toggleAll(!allOpen),
              child: Text(allOpen ? 'Close all' : 'Open all'),
            ),
          ],
        ),
        for (final (i, part) in parts.indexed)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: _Source(
              key: Key('frq-source-$i'),
              part: part,
              title: part.title ?? 'Source ${i + 1}',
              open: widget.open.contains(i),
              onToggle: () => _toggle(i),
            ),
          ),
      ],
    );
  }
}

/// One document of a long set: its title and first words, or all of it.
class _Source extends StatelessWidget {
  const _Source({
    super.key,
    required this.part,
    required this.title,
    required this.open,
    required this.onToggle,
  });

  final Stimulus part;
  final String title;
  final bool open;
  final VoidCallback onToggle;

  bool get _isText => part.type == 'passage' && part.text != null;

  String get _preview {
    final caption = part.table?.caption ?? part.figure?['caption'];
    final words = part.text ?? part.image?.credit ?? asString(caption);
    return words.replaceAll(RegExp(r'\s+'), ' ');
  }

  @override
  Widget build(BuildContext context) {
    final header = AppCard(
      padding: EdgeInsets.zero,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          DisclosureHeader(
            title: title,
            preview: open ? '' : _preview,
            open: open,
            onToggle: onToggle,
          ),
          if (open && _isText)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 14),
              child: part.isLongPassage
                  ? PassageBody(stimulus: part)
                  : Text(
                      part.text!,
                      style: const TextStyle(fontSize: 15.5, height: 1.5),
                    ),
            ),
        ],
      ),
    );
    if (!open || _isText) return header;
    // A table or figure needs the full width, so it gets a card of its own
    // under the title rather than a card inside this one.
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        header,
        Gap.xs,
        StimulusView(stimulus: _untitled(part), dense: true),
      ],
    );
  }
}

/// A program or a picture without its title, which its card would print again
/// right under the title that opened it; anything else as it is.
Stimulus _untitled(Stimulus part) => part.isCode || part.isImage
    ? Stimulus(type: part.type, text: part.text, image: part.image)
    : part;

/// The tappable title of something that opens and closes in place.
class DisclosureHeader extends StatelessWidget {
  const DisclosureHeader({
    super.key,
    required this.title,
    required this.open,
    required this.onToggle,
    this.preview = '',
  });

  final String title;

  /// A line of what is inside, shown under the title.
  final String preview;
  final bool open;
  final VoidCallback onToggle;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Semantics(
      container: true,
      button: true,
      expanded: open,
      label: title,
      excludeSemantics: true,
      onTap: onToggle,
      child: InkWell(
        onTap: onToggle,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 52),
          child: Padding(
            padding: const EdgeInsets.fromLTRB(16, 10, 12, 10),
            child: Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(
                        title,
                        style: TextStyle(
                          fontFamily: AppTheme.displayFont,
                          fontWeight: FontWeight.w600,
                          fontSize: 16,
                          color: scheme.primary,
                        ),
                      ),
                      if (preview.isNotEmpty)
                        Text(
                          preview,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: TextStyle(color: scheme.onSurfaceVariant),
                        ),
                    ],
                  ),
                ),
                Gap.s,
                Icon(
                  open ? Icons.expand_less_rounded : Icons.expand_more_rounded,
                  color: scheme.primary,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Opens the task's sources over the page, so that a student writing part C
/// does not have to scroll back to the top to read them.
Future<void> showSourcesSheet(
  BuildContext context, {
  required Stimulus stimulus,
  required Set<int> open,
}) => showModalBottomSheet<void>(
  context: context,
  isScrollControlled: true,
  useSafeArea: true,
  showDragHandle: true,
  builder: (context) => DraggableScrollableSheet(
    expand: false,
    initialChildSize: 0.95,
    minChildSize: 0.5,
    maxChildSize: 1,
    builder: (context, controller) => ListView(
      key: const Key('frq-sources-sheet'),
      controller: controller,
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 32),
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                stimulus.title ?? 'Sources',
                style: Theme.of(context).textTheme.titleLarge,
              ),
            ),
            IconButton(
              tooltip: 'Back to the task',
              icon: const Icon(Icons.close_rounded),
              onPressed: () => Navigator.of(context).pop(),
            ),
          ],
        ),
        Gap.s,
        TaskSources(stimulus: stimulus, open: open),
      ],
    ),
  ),
);
