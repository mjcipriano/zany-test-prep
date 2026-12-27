import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../domain/models/reference_sheet.dart';

/// A large table of numbers that scrolls both ways while its row and column
/// headings stay in view. A tap marks a cell with its row and column, which
/// makes the lookup easy to follow on a small screen.
class NumberGrid extends StatefulWidget {
  const NumberGrid({super.key, required this.grid, this.controller});

  final GridItem grid;

  /// Scrolls the rows; a bottom sheet passes its own.
  final ScrollController? controller;

  @override
  State<NumberGrid> createState() => _NumberGridState();
}

class _NumberGridState extends State<NumberGrid> {
  final _sideways = ScrollController();

  /// The row headings follow the rows.
  final _heads = ScrollController();
  (int, int)? _marked;

  @override
  void dispose() {
    _sideways.dispose();
    _heads.dispose();
    super.dispose();
  }

  bool _onScroll(ScrollNotification n) {
    if (n.metrics.axis != Axis.vertical || !_heads.hasClients) return false;
    final to = n.metrics.pixels.clamp(0.0, _heads.position.maxScrollExtent);
    if (to != _heads.offset) _heads.jumpTo(to);
    return false;
  }

  /// Room for the sideways scrollbar under the last row.
  static const _end = EdgeInsets.only(bottom: 12);

  static double _widest(Iterable<String> texts, TextStyle style, TextScaler s) {
    // The longest strings are the widest in a face with equal digits.
    final longest = texts.fold(0, (n, t) => t.length > n ? t.length : n);
    var width = 0.0;
    for (final t in texts.where((t) => t.length >= longest - 1)) {
      final p = TextPainter(
        text: TextSpan(text: t, style: style),
        textDirection: TextDirection.ltr,
        textScaler: s,
      )..layout();
      if (p.width > width) width = p.width;
      p.dispose();
    }
    return width;
  }

  @override
  Widget build(BuildContext context) {
    final grid = widget.grid;
    final scheme = Theme.of(context).colorScheme;
    final scaler = MediaQuery.textScalerOf(context);
    final base = DefaultTextStyle.of(context).style.copyWith(
      fontSize: 14,
      height: 1.2,
      fontFeatures: const [FontFeature.tabularFigures()],
      color: scheme.onSurface,
    );
    final strong = base.copyWith(fontWeight: FontWeight.w700);
    final cell =
        _widest(
          {for (final r in grid.rows) ...r.values, ...grid.columns},
          strong,
          scaler,
        ) +
        14;
    final head =
        _widest(
          {
            grid.corner,
            grid.secondTitle,
            for (final r in grid.rows) r.head, //
          },
          strong,
          scaler,
        ) +
        20;
    final wide = grid.secondColumns.isEmpty
        ? cell
        : [
            cell,
            _widest(grid.secondColumns, strong, scaler) + 12,
          ].reduce((a, b) => a > b ? a : b);
    final row = scaler.scale(14) * 1.2 + 14;
    final headings = scheme.surfaceContainerHighest;
    final mark = scheme.primaryContainer;

    Color? tint(int r, int c) {
      if (_marked == (r, c)) return scheme.primary;
      final (mr, mc) = _marked ?? (-1, -1);
      if ((r == mr && c <= mc) || (c == mc && r <= mr)) return mark;
      return r.isOdd ? scheme.surfaceContainerLow : scheme.surfaceContainerHigh;
    }

    // Headings are for the eye: each number says its own row and column.
    Widget headingRow(List<String> titles) => ExcludeSemantics(
      child: SizedBox(
        height: row,
        child: Row(
          children: [
            for (final (c, t) in titles.indexed)
              Container(
                width: wide,
                alignment: Alignment.center,
                color: _marked?.$2 == c ? mark : headings,
                child: Text(t, style: strong, maxLines: 1, softWrap: false),
              ),
          ],
        ),
      ),
    );

    Widget corner(String title) => Container(
      height: row,
      width: head,
      alignment: Alignment.center,
      color: headings,
      child: Text(title, style: strong, maxLines: 1),
    );

    Widget number(int r, int c) {
      final value = grid.rows[r].values[c];
      return GestureDetector(
        behavior: HitTestBehavior.opaque,
        // Only a reading aid, so not an action for a screen reader, which
        // hears the row and column with every number instead.
        excludeFromSemantics: true,
        onTap: () =>
            setState(() => _marked = _marked == (r, c) ? null : (r, c)),
        child: Semantics(
          container: true,
          label:
              '${grid.corner} ${grid.rows[r].head}, column '
              '${grid.columns[c]}: $value',
          excludeSemantics: true,
          child: Container(
            width: wide,
            alignment: Alignment.center,
            color: tint(r, c),
            child: Text(
              value,
              maxLines: 1,
              softWrap: false,
              style: _marked == (r, c)
                  ? strong.copyWith(color: scheme.onPrimary)
                  : base,
            ),
          ),
        ),
      );
    }

    return DecoratedBox(
      position: DecorationPosition.foreground,
      decoration: BoxDecoration(
        border: Border.all(color: AppColors.of(context).border, width: 1.5),
        borderRadius: BorderRadius.circular(12),
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(12),
        child: NotificationListener<ScrollNotification>(
          onNotification: _onScroll,
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              SizedBox(
                width: head,
                child: ExcludeSemantics(
                  child: Column(
                    children: [
                      corner(grid.corner),
                      if (grid.secondColumns.isNotEmpty)
                        corner(grid.secondTitle),
                      Expanded(
                        child: ListView.builder(
                          controller: _heads,
                          primary: false,
                          physics: const NeverScrollableScrollPhysics(),
                          padding: _end,
                          itemExtent: row,
                          itemCount: grid.rows.length,
                          itemBuilder: (context, r) => Container(
                            alignment: Alignment.center,
                            color: _marked?.$1 == r ? mark : headings,
                            child: Text(
                              grid.rows[r].head,
                              style: strong,
                              maxLines: 1,
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              Expanded(
                child: Scrollbar(
                  controller: _sideways,
                  thumbVisibility: true,
                  notificationPredicate: (n) =>
                      n.metrics.axis == Axis.horizontal,
                  child: SingleChildScrollView(
                    controller: _sideways,
                    scrollDirection: Axis.horizontal,
                    child: SizedBox(
                      width: wide * grid.columns.length,
                      child: Column(
                        children: [
                          headingRow(grid.columns),
                          if (grid.secondColumns.isNotEmpty)
                            headingRow(grid.secondColumns),
                          Expanded(
                            child: ListView.builder(
                              controller: widget.controller,
                              padding: _end,
                              itemExtent: row,
                              itemCount: grid.rows.length,
                              itemBuilder: (context, r) => Row(
                                crossAxisAlignment: CrossAxisAlignment.stretch,
                                children: [
                                  for (var c = 0; c < grid.columns.length; c++)
                                    number(r, c),
                                ],
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
