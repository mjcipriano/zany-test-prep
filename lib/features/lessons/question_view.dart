import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../design/ledge_border.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/question.dart';
import '../../domain/services/answer_checker.dart';
import 'figure_view.dart';
import 'image_card.dart';
import 'passage_panel.dart';

/// Renders a single question and its input. Stateless: the player owns state.
class QuestionView extends StatelessWidget {
  const QuestionView({
    super.key,
    required this.question,
    required this.answered,
    required this.selectedChoiceId,
    required this.textController,
    required this.onSelectChoice,
  });

  final Question question;
  final bool answered;
  final String? selectedChoiceId;
  final TextEditingController textController;
  final ValueChanged<String> onSelectChoice;

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: kPagePadding,
      children: [
        if (question.stimulus != null) ...[
          StimulusView(
            stimulus: question.stimulus!,
            focus: askedMarker(question.prompt),
          ),
          Gap.m,
        ],
        // Body face, not the display face: prompts carry maths symbols.
        Text(
          question.prompt,
          style: TextStyle(
            fontFamily: AppTheme.bodyFont,
            fontSize: 21,
            fontWeight: FontWeight.w700,
            height: 1.3,
            color: Theme.of(context).colorScheme.onSurface,
          ),
        ),
        Gap.l,
        if (question.type.isStudentProduced)
          _ProducedInput(controller: textController, answered: answered)
        else
          ...question.choices.map(
            (c) => Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: _VerdictMotion(
                // The right answer pops; a wrong pick shakes; the rest stay put.
                verdict: !answered
                    ? null
                    : c.id == question.correctChoice
                    ? true
                    : (selectedChoiceId == c.id ? false : null),
                child: PressScale(
                  enabled: !answered,
                  child: _ChoiceButton(
                    choice: c,
                    selected: selectedChoiceId == c.id,
                    answered: answered,
                    isCorrect: c.id == question.correctChoice,
                    onTap: answered ? null : () => onSelectChoice(c.id),
                  ),
                ),
              ),
            ),
          ),
      ],
    );
  }
}

/// A short motion when an answer is checked: the correct choice swells
/// slightly and settles, a wrong pick shakes from side to side. Nothing moves
/// when the system asks for no animation.
class _VerdictMotion extends StatelessWidget {
  const _VerdictMotion({required this.verdict, required this.child});

  /// true for the correct choice, false for a wrong pick, null for no motion.
  final bool? verdict;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final verdict = this.verdict;
    // The builder is always present so the choice keeps its place in the tree
    // (and its colour transition) when the verdict arrives.
    return TweenAnimationBuilder<double>(
      tween: Tween<double>(begin: 0, end: verdict == null ? 0 : 1),
      duration: context.reduceMotion || verdict == null
          ? Duration.zero
          : Duration(milliseconds: verdict ? 320 : 380),
      curve: Curves.easeOut,
      child: child,
      builder: (context, t, child) {
        var dx = 0.0;
        var scale = 1.0;
        if (verdict == true) {
          scale = 1 + 0.03 * math.sin(math.pi * t);
        } else if (verdict == false) {
          dx = 7 * math.sin(3 * math.pi * t) * (1 - t);
        }
        return Transform.translate(
          offset: Offset(dx, 0),
          child: Transform.scale(scale: scale, child: child),
        );
      },
    );
  }
}

class _ChoiceButton extends StatelessWidget {
  const _ChoiceButton({
    required this.choice,
    required this.selected,
    required this.answered,
    required this.isCorrect,
    required this.onTap,
  });

  final Choice choice;
  final bool selected;
  final bool answered;
  final bool isCorrect;
  final VoidCallback? onTap;

  /// What a screen reader says for this choice: "Choice B: 42", plus its
  /// state once the answer is checked ("correct answer", "your answer,
  /// incorrect").
  String get semanticLabel {
    final base = 'Choice ${choice.id}: ${choice.text}';
    if (!answered) return base;
    if (isCorrect && selected) return '$base, your answer, correct';
    if (isCorrect) return '$base, correct answer';
    if (selected) return '$base, your answer, incorrect';
    return base;
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final colors = AppColors.of(context);
    Color border = scheme.outlineVariant;
    Color letterBorder = scheme.outline;
    Color bg = scheme.surfaceContainerHigh;
    final Color fg = scheme.onSurface;
    // The picked letter is filled in, so "selected" never relies on colour.
    var letterFill = Colors.transparent;
    var letterFg = fg;
    IconData? trailing;
    String? trailingLabel;

    if (answered) {
      if (isCorrect) {
        border = letterBorder = colors.correct;
        bg = AppTheme.correct.withValues(alpha: 0.14);
        trailing = Icons.check_circle_rounded;
        trailingLabel = 'Correct';
      } else if (selected) {
        border = letterBorder = colors.incorrect;
        bg = AppTheme.incorrect.withValues(alpha: 0.12);
        trailing = Icons.cancel_rounded;
        trailingLabel = 'Incorrect';
      }
    } else if (selected) {
      border = letterBorder = scheme.primary;
      bg = scheme.primaryContainer;
    }
    if (selected && answered) {
      letterFill = isCorrect ? colors.correctFill : colors.incorrectFill;
      letterFg = Colors.white;
    } else if (selected) {
      letterFill = scheme.primary;
      letterFg = scheme.onPrimary;
    }

    return Semantics(
      container: true,
      button: true,
      selected: selected,
      enabled: onTap != null,
      label: semanticLabel,
      onTap: onTap,
      excludeSemantics: true,
      child: AnimatedContainer(
        duration: context.reduceMotion
            ? Duration.zero
            : const Duration(milliseconds: 180),
        // A chunky tile: the outline doubles as the ledge under it.
        decoration: ShapeDecoration(
          color: bg,
          shape: LedgeBorder(
            side: BorderSide(color: border, width: 2),
            borderRadius: BorderRadius.circular(AppTheme.controlRadius),
            ledgeColor: border,
          ),
        ),
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            onTap: onTap,
            borderRadius: BorderRadius.circular(AppTheme.controlRadius),
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 14, 16, 18),
              child: Row(
                children: [
                  Container(
                    constraints: const BoxConstraints(
                      minWidth: 30,
                      minHeight: 30,
                    ),
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: letterFill,
                      border: Border.all(color: letterBorder, width: 2),
                    ),
                    child: Text(
                      choice.id,
                      style: TextStyle(
                        fontFamily: AppTheme.displayFont,
                        fontWeight: FontWeight.w700,
                        color: letterFg,
                      ),
                    ),
                  ),
                  Gap.m,
                  Expanded(
                    child: Text(
                      choice.text,
                      style: TextStyle(fontSize: 16, color: fg),
                    ),
                  ),
                  if (trailing != null)
                    Icon(
                      trailing,
                      semanticLabel: trailingLabel,
                      color: isCorrect ? colors.correct : colors.incorrect,
                    ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _ProducedInput extends StatelessWidget {
  const _ProducedInput({required this.controller, required this.answered});
  final TextEditingController controller;
  final bool answered;

  /// Puts [character] in place of the selection, or at the end. Number pads
  /// often have no slash and some have no minus sign.
  void _insert(String character) {
    final value = controller.value;
    final at = value.selection.isValid
        ? value.selection
        : TextSelection.collapsed(offset: value.text.length);
    controller.value = TextEditingValue(
      text: value.text.replaceRange(at.start, at.end, character),
      selection: TextSelection.collapsed(offset: at.start + character.length),
    );
  }

  @override
  Widget build(BuildContext context) {
    const label = 'Enter your answer';
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            // The field itself is announced with this label.
            Expanded(
              child: ExcludeSemantics(
                child: Text(
                  label,
                  style: Theme.of(context).textTheme.labelLarge,
                ),
              ),
            ),
            if (!answered)
              for (final (sign, name) in const [
                ('−', 'Minus sign'),
                ('/', 'Fraction slash'),
              ]) ...[
                Gap.s,
                Semantics(
                  button: true,
                  label: name,
                  excludeSemantics: true,
                  onTap: () => _insert(sign),
                  child: OutlinedButton(
                    style: OutlinedButton.styleFrom(
                      minimumSize: const Size(56, 48),
                      padding: EdgeInsets.zero,
                    ),
                    onPressed: () => _insert(sign),
                    child: Text(sign, style: const TextStyle(fontSize: 20)),
                  ),
                ),
              ],
          ],
        ),
        Gap.s,
        MergeSemantics(
          child: Semantics(
            label: label,
            child: TextField(
              controller: controller,
              enabled: !answered,
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
                signed: true,
              ),
              // Room for the note under the field above the keyboard.
              scrollPadding: const EdgeInsets.fromLTRB(20, 20, 20, 110),
              style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w700),
              decoration: const InputDecoration(hintText: 'e.g. 12 or 3/4'),
            ),
          ),
        ),
        // How to type this on the test, before the answer is checked.
        if (!answered)
          ValueListenableBuilder(
            valueListenable: controller,
            builder: (context, value, _) {
              final note = TypedEntry.read(value.text).note;
              if (note == null) return const SizedBox.shrink();
              return Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Semantics(liveRegion: true, child: Text(note)),
              );
            },
          ),
      ],
    );
  }
}

/// The number of the marker a prompt asks about ("the portion marked [7]",
/// "the point marked [3]"), or null when it names none.
int? askedMarker(String prompt) {
  final m = RegExp(r'marked \[(\d+)\]').firstMatch(prompt);
  return m == null ? null : int.parse(m.group(1)!);
}

/// A tested portion of an essay, written `[3: wording]`, or a point in it,
/// written `[3]`.
final _marker = RegExp(r'\[(\d+)(?:: [^\]]+)?\]');

/// [text] as spans in which every marker is bold and the marker numbered
/// [focus], the one the question asks about, also has a tinted background,
/// so that it can be found in a long essay.
List<InlineSpan> markedSpans(String text, {int? focus, required Color tint}) {
  final spans = <InlineSpan>[];
  var from = 0;
  for (final m in _marker.allMatches(text)) {
    if (m.start > from) {
      spans.add(TextSpan(text: text.substring(from, m.start)));
    }
    final asked = int.parse(m.group(1)!) == focus;
    final style = TextStyle(
      fontWeight: FontWeight.w700,
      backgroundColor: asked ? tint : null,
    );
    spans.add(TextSpan(text: m.group(0), style: style));
    from = m.end;
  }
  if (from < text.length) {
    spans.add(TextSpan(text: text.substring(from)));
  }
  return spans;
}

/// A stimulus as an exam shows it: a passage, a pair of passages, a table, a
/// figure, a picture, a program, or several of these one under another.
class StimulusView extends StatelessWidget {
  const StimulusView({
    super.key,
    required this.stimulus,
    this.focus,
    this.dense = false,
  });

  final Stimulus stimulus;

  /// The marker the question asks about, if the stimulus is a marked essay.
  final int? focus;

  /// Tables with shorter rows, for a set that stacks several of them.
  final bool dense;

  @override
  Widget build(BuildContext context) {
    if (stimulus.isSet) {
      // An introduction and its tables or figures, one under another.
      final pieces = <Widget>[];
      for (final part in stimulus.parts) {
        if (pieces.isNotEmpty) pieces.add(Gap.s);
        pieces.add(StimulusView(stimulus: part, focus: focus, dense: true));
      }
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: pieces,
      );
    }
    if (stimulus.isFigure && stimulus.figure != null) {
      return FigureView(figure: stimulus.figure!);
    }
    if (stimulus.isImage && stimulus.image != null) {
      return ImageCard(title: stimulus.title, image: stimulus.image!);
    }
    if (stimulus.isCode) {
      return CodeCard(
        title: stimulus.title ?? 'Program',
        code: stimulus.text ?? '',
      );
    }
    if (stimulus.isLongPassage) {
      return LongPassagePanel(stimulus: stimulus);
    }
    if (stimulus.isTable && stimulus.table != null) {
      final t = stimulus.table!;
      return AppCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (t.caption != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Text(
                  t.caption!,
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
              ),
            SideScroll(
              child: DataTable(
                columnSpacing: 22,
                horizontalMargin: 8,
                headingRowHeight: dense ? 38 : null,
                dataRowMinHeight: dense ? 34 : null,
                dataRowMaxHeight: dense ? 38 : null,
                columns: [
                  for (final h in t.headers)
                    DataColumn(
                      label: Text(
                        h,
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                    ),
                ],
                rows: [
                  for (final r in t.rows)
                    DataRow(cells: [for (final c in r) DataCell(Text(c))]),
                ],
              ),
            ),
          ],
        ),
      );
    }
    if (stimulus.isPaired) {
      return Column(
        children: [
          _PassageCard(title: 'Text 1', text: stimulus.text ?? ''),
          Gap.s,
          _PassageCard(title: 'Text 2', text: stimulus.textB ?? ''),
        ],
      );
    }
    return _PassageCard(
      title: stimulus.title ?? 'Passage',
      text: stimulus.text ?? '',
      focus: focus,
    );
  }
}

/// Content that may be wider than the screen (a table, a program). It scrolls
/// sideways, and a bar under it shows when there is more to see: without the
/// bar a cut-off line looks complete.
class SideScroll extends StatefulWidget {
  const SideScroll({super.key, required this.child});
  final Widget child;

  @override
  State<SideScroll> createState() => _SideScrollState();
}

class _SideScrollState extends State<SideScroll> {
  final _controller = ScrollController();

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scrollbar(
      controller: _controller,
      thumbVisibility: true,
      child: SingleChildScrollView(
        controller: _controller,
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.only(bottom: 10),
        child: widget.child,
      ),
    );
  }
}

/// A program listing in a fixed-width font. Lines never wrap, so indentation
/// keeps its meaning; a long line scrolls sideways.
class CodeCard extends StatelessWidget {
  const CodeCard({super.key, required this.title, required this.code});
  final String title;
  final String code;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AppCard(
      color: scheme.surfaceContainer,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: Theme.of(context).textTheme.labelLarge?.copyWith(
              color: scheme.primary,
              fontFamily: AppTheme.displayFont,
              fontWeight: FontWeight.w700,
            ),
          ),
          Gap.s,
          SideScroll(
            child: Text(
              code,
              softWrap: false,
              style: const TextStyle(
                fontFamily: AppTheme.codeFont,
                fontFamilyFallback: ['monospace', 'Courier New', 'Courier'],
                // no ligatures: every character of a program is shown as typed
                fontFeatures: [
                  FontFeature.disable('liga'),
                  FontFeature.disable('calt'),
                ],
                fontSize: 14,
                height: 1.45,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _PassageCard extends StatelessWidget {
  const _PassageCard({required this.title, required this.text, this.focus});
  final String title;
  final String text;
  final int? focus;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    const style = TextStyle(fontSize: 15.5, height: 1.5);
    final tint = scheme.primary.withValues(alpha: 0.22);
    final spans = markedSpans(text, focus: focus, tint: tint);
    final body = spans.length > 1
        ? Text.rich(TextSpan(children: spans), style: style)
        : Text(text, style: style);
    return AppCard(
      color: scheme.surfaceContainer,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            title,
            style: Theme.of(context).textTheme.labelLarge?.copyWith(
              color: scheme.primary,
              fontFamily: AppTheme.displayFont,
              fontWeight: FontWeight.w700,
            ),
          ),
          Gap.s,
          body,
        ],
      ),
    );
  }
}
