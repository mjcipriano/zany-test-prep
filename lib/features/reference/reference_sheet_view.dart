import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/reference_providers.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/formula.dart';
import '../../domain/models/reference_sheet.dart';
import '../lessons/question_view.dart' show SideScroll;
import 'formula_text.dart';
import 'number_grid.dart';
import 'periodic_table.dart';
import 'shape_drawing.dart';

/// A reference sheet: its sections as chips along the top and the chosen
/// section under them. Used in the sheet over a question and on its own page.
class ReferenceSheetView extends ConsumerWidget {
  const ReferenceSheetView({super.key, required this.sheet, this.controller});

  final ReferenceSheet sheet;

  /// Scrolls the section; a bottom sheet passes its own.
  final ScrollController? controller;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final chosen = ref.watch(referenceSectionProvider(sheet.id));
    final section = sheet.sections.firstWhere(
      (s) => s.id == chosen,
      orElse: () => sheet.sections.first,
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (sheet.sections.length > 1)
          _SectionPicker(
            sections: sheet.sections,
            current: section,
            onPick: (id) =>
                ref.read(referenceSectionProvider(sheet.id).notifier).state =
                    id,
          ),
        Expanded(
          child: KeyedSubtree(
            key: ValueKey('reference-${sheet.id}-${section.id}'),
            child: _SectionBody(
              section: section,
              about: sheet.about,
              controller: controller,
            ),
          ),
        ),
      ],
    );
  }
}

class _SectionPicker extends StatefulWidget {
  const _SectionPicker({
    required this.sections,
    required this.current,
    required this.onPick,
  });

  final List<ReferenceSection> sections;
  final ReferenceSection current;
  final ValueChanged<String> onPick;

  @override
  State<_SectionPicker> createState() => _SectionPickerState();
}

class _SectionPickerState extends State<_SectionPicker> {
  final _current = GlobalKey();

  @override
  void initState() {
    super.initState();
    _reveal(Duration.zero);
  }

  @override
  void didUpdateWidget(_SectionPicker old) {
    super.didUpdateWidget(old);
    if (old.current.id != widget.current.id) {
      _reveal(
        context.reduceMotion
            ? Duration.zero
            : const Duration(milliseconds: 200),
      );
    }
  }

  /// Brings the chosen chip into view.
  void _reveal(Duration duration) =>
      WidgetsBinding.instance.addPostFrameCallback((_) {
        final chip = _current.currentContext;
        if (chip == null) return;
        Scrollable.ensureVisible(chip, alignment: 0.5, duration: duration);
      });

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
      child: Row(
        children: [
          for (final s in widget.sections)
            Padding(
              key: s.id == widget.current.id ? _current : null,
              padding: const EdgeInsets.only(right: 8),
              child: ChoiceChip(
                key: Key('reference-section-${s.id}'),
                label: Text(s.title),
                selected: s.id == widget.current.id,
                onSelected: (_) => widget.onPick(s.id),
              ),
            ),
        ],
      ),
    );
  }
}

class _SectionBody extends StatelessWidget {
  const _SectionBody({
    required this.section,
    required this.about,
    required this.controller,
  });

  final ReferenceSection section;
  final String about;
  final ScrollController? controller;

  @override
  Widget build(BuildContext context) {
    final quiet = TextStyle(
      color: Theme.of(context).colorScheme.onSurfaceVariant,
      height: 1.4,
    );
    final intro = section.intro.isEmpty
        ? null
        : Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: MaybeMath(section.intro, style: quiet),
          );
    final grid = section.items.whereType<GridItem>().firstOrNull;
    if (grid != null) {
      // The table fills the page and scrolls inside it. When the text is so
      // large that the words would take the page, they scroll on their own.
      return LayoutBuilder(
        builder: (context, room) => Padding(
          padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (intro != null)
                ConstrainedBox(
                  constraints: BoxConstraints(maxHeight: room.maxHeight * 0.3),
                  child: SingleChildScrollView(primary: false, child: intro),
                ),
              Expanded(
                child: NumberGrid(grid: grid, controller: controller),
              ),
            ],
          ),
        ),
      );
    }
    return ListView(
      controller: controller,
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 32),
      children: [
        ?intro,
        for (final item in section.items)
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: _item(context, item),
          ),
        Gap.xs,
        Text(about, style: quiet.copyWith(fontSize: 13)),
      ],
    );
  }

  Widget _item(BuildContext context, ReferenceItem item) => switch (item) {
    FormulaItem() => _Card(child: _Formula(item)),
    ShapeItem() => _Card(child: _Shape(item)),
    FactItem(:final text) => _Card(
      child: Text(text, style: const TextStyle(fontSize: 16, height: 1.4)),
    ),
    SymbolsItem() => _Card(merge: false, child: _Symbols(item)),
    TableItem() => _Card(merge: false, child: _SmallTable(item)),
    CodeItem() => _Card(child: _Code(item)),
    ElementsItem(:final elements) => PeriodicTable(elements: elements),
    // Handled above: a grid has the page to itself.
    GridItem() => const SizedBox.shrink(),
  };
}

/// One entry, read by a screen reader as one item unless [merge] is off.
class _Card extends StatelessWidget {
  const _Card({required this.child, this.merge = true});
  final Widget child;
  final bool merge;

  @override
  Widget build(BuildContext context) {
    final card = AppCard(
      padding: const EdgeInsets.fromLTRB(14, 11, 14, 11),
      child: child,
    );
    return merge ? MergeSemantics(child: card) : card;
  }
}

/// A table cell that says what it belongs to, because a screen reader meets
/// it without its row and column in view.
Widget _spoken(String label, Widget cell) => Semantics(
  container: true,
  label: label,
  excludeSemantics: true,
  child: cell,
);

TextStyle _labelStyle(BuildContext context) => TextStyle(
  fontWeight: FontWeight.w700,
  fontSize: 14,
  color: Theme.of(context).colorScheme.primary,
);

TextStyle _noteStyle(BuildContext context) => TextStyle(
  fontSize: 14,
  height: 1.35,
  color: Theme.of(context).colorScheme.onSurfaceVariant,
);

class _Formula extends StatelessWidget {
  const _Formula(this.item);
  final FormulaItem item;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        MaybeMath(item.label, style: _labelStyle(context)),
        for (final line in item.lines) ...[
          const SizedBox(height: 8),
          if (line.name.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(bottom: 4),
              child: MaybeMath(line.name, style: _noteStyle(context)),
            ),
          FormulaText(line.math, say: line.say),
        ],
        if (item.note.isNotEmpty) ...[
          const SizedBox(height: 7),
          MaybeMath(item.note, style: _noteStyle(context)),
        ],
      ],
    );
  }
}

class _Shape extends StatelessWidget {
  const _Shape(this.item);
  final ShapeItem item;

  @override
  Widget build(BuildContext context) {
    final drawing = ShapeDrawing(item.shape);
    final formula = _Formula(item.formula);
    // Side by side until the text is large enough to need the width.
    if (MediaQuery.textScalerOf(context).scale(10) > 13) {
      return Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [drawing, Gap.s, formula],
      );
    }
    return Row(
      children: [
        drawing,
        const SizedBox(width: 14),
        Expanded(child: formula),
      ],
    );
  }
}

class _Symbols extends StatelessWidget {
  const _Symbols(this.item);
  final SymbolsItem item;

  @override
  Widget build(BuildContext context) {
    return Table(
      columnWidths: const {0: IntrinsicColumnWidth(), 1: FlexColumnWidth()},
      defaultVerticalAlignment: TableCellVerticalAlignment.baseline,
      textBaseline: TextBaseline.alphabetic,
      children: [
        for (final row in item.rows)
          TableRow(
            children: [
              ExcludeSemantics(
                child: Padding(
                  padding: const EdgeInsets.only(right: 16),
                  child: MaybeMath(
                    row.first,
                    style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
              ),
              _spoken(
                '${speakMath(row.first, prose: true)}: '
                '${speakMath(row.last, prose: true)}',
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 4),
                  child: MaybeMath(
                    row.last,
                    style: const TextStyle(fontSize: 15),
                  ),
                ),
              ),
            ],
          ),
      ],
    );
  }
}

class _SmallTable extends StatelessWidget {
  const _SmallTable(this.item);
  final TableItem item;

  /// "30°, sin θ: one half"; a table of names and values needs no heading.
  String _cellLabel(List<String> row, int column) {
    String say(String text) => speakMath(text, prose: true);
    if (item.typed && column == row.length - 1) {
      return '${say(row.first)}: type ${row[column]}';
    }
    final heading = item.headers.length > 2
        ? ', ${say(item.headers[column])}'
        : '';
    return '${say(row.first)}$heading: ${say(row[column])}';
  }

  @override
  Widget build(BuildContext context) {
    final line = BorderSide(
      color: Theme.of(context).colorScheme.outlineVariant,
    );
    Widget cell(String text, {bool head = false}) => Padding(
      padding: const EdgeInsets.fromLTRB(0, 7, 10, 7),
      child: MaybeMath(
        text,
        style: TextStyle(
          fontSize: 15,
          fontWeight: head ? FontWeight.w700 : null,
        ),
      ),
    );
    Widget typed(String text) => Padding(
      padding: const EdgeInsets.fromLTRB(0, 7, 0, 7),
      child: Text(
        text,
        style: const TextStyle(
          fontFamily: AppTheme.codeFont,
          fontFeatures: [
            FontFeature.disable('liga'),
            FontFeature.disable('calt'),
          ],
          fontSize: 14,
          height: 1.35,
        ),
      ),
    );
    // Two columns are a name and a value and share the width; more columns
    // are short and may need to scroll at large text sizes.
    final table = Table(
      defaultColumnWidth: item.headers.length > 2
          ? const IntrinsicColumnWidth(flex: 1)
          : const FlexColumnWidth(),
      defaultVerticalAlignment: TableCellVerticalAlignment.middle,
      border: TableBorder(horizontalInside: line),
      children: [
        TableRow(
          children: [
            for (final h in item.headers)
              ExcludeSemantics(child: cell(h, head: true)),
          ],
        ),
        for (final r in item.rows)
          TableRow(
            children: [
              for (final (i, text) in r.indexed)
                if (i == 0)
                  ExcludeSemantics(child: cell(text))
                else
                  _spoken(
                    _cellLabel(r, i),
                    item.typed && i == r.length - 1 ? typed(text) : cell(text),
                  ),
            ],
          ),
      ],
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (item.caption.isNotEmpty)
          Text(item.caption, style: _labelStyle(context)),
        if (item.headers.length > 2)
          LayoutBuilder(
            builder: (context, room) => SideScroll(
              child: ConstrainedBox(
                constraints: BoxConstraints(minWidth: room.maxWidth),
                child: IntrinsicWidth(child: table),
              ),
            ),
          )
        else
          table,
        if (item.note.isNotEmpty) ...[
          Gap.xs,
          MaybeMath(item.note, style: _noteStyle(context)),
        ],
      ],
    );
  }
}

class _Code extends StatelessWidget {
  const _Code(this.item);
  final CodeItem item;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(item.label, style: _labelStyle(context)),
        Gap.xs,
        SideScroll(
          child: Text(
            item.code,
            softWrap: false,
            style: const TextStyle(
              fontFamily: AppTheme.codeFont,
              fontFamilyFallback: ['monospace', 'Courier New', 'Courier'],
              fontFeatures: [
                FontFeature.disable('liga'),
                FontFeature.disable('calt'),
              ],
              fontSize: 14.5,
              height: 1.4,
            ),
          ),
        ),
        Text(item.text, style: const TextStyle(fontSize: 15, height: 1.4)),
      ],
    );
  }
}
