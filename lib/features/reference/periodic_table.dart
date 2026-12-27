import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/reference_sheet.dart';
import '../lessons/question_view.dart' show SideScroll;

/// The periodic table at a readable size: it scrolls sideways, and a tap on
/// an element shows its name, number and mass above the table.
class PeriodicTable extends StatefulWidget {
  const PeriodicTable({super.key, required this.elements});

  final List<ChemicalElement> elements;

  @override
  State<PeriodicTable> createState() => _PeriodicTableState();
}

class _PeriodicTableState extends State<PeriodicTable> {
  ChemicalElement? _picked;

  static const _groups = 18;

  /// First element of the two rows set apart under the table.
  static const _apart = [57, 89];

  /// Row (0 to 8) and column (1 to 18) of an element. Rows 7 and 8 are the
  /// two rows set apart: 57 to 71 and 89 to 103.
  static (int, int) _place(ChemicalElement e) {
    for (final (i, first) in _apart.indexed) {
      final along = e.number - first;
      if (along >= 0 && along < 15) return (7 + i, 3 + along);
    }
    return (e.period - 1, e.group ?? 3);
  }

  @override
  Widget build(BuildContext context) {
    final k = (MediaQuery.textScalerOf(context).scale(10) / 10).clamp(1.0, 2.0);
    final cell = Size(48 * k, 53 * k);
    final at = {for (final e in widget.elements) _place(e): e};
    final scheme = Theme.of(context).colorScheme;
    final quiet = TextStyle(
      fontSize: 11,
      fontWeight: FontWeight.w600,
      color: scheme.onSurfaceVariant,
    );

    Widget square(int r, int c) {
      final e = at[(r, c)];
      if (e != null) {
        return _Element(
          element: e,
          size: cell,
          picked: _picked == e,
          onTap: () => setState(() => _picked = _picked == e ? null : e),
        );
      }
      // Where the two rows below belong.
      final gap = c == 3 && (r == 5 || r == 6);
      return SizedBox.fromSize(
        size: cell,
        child: gap
            ? ExcludeSemantics(
                child: Center(
                  child: Text(r == 5 ? '57–71' : '89–103', style: quiet),
                ),
              )
            : null,
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        _Detail(element: _picked),
        Gap.s,
        SideScroll(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              ExcludeSemantics(
                child: Row(
                  children: [
                    for (var g = 1; g <= _groups; g++)
                      SizedBox(
                        width: cell.width,
                        child: Center(child: Text('$g', style: quiet)),
                      ),
                  ],
                ),
              ),
              Gap.xs,
              for (var r = 0; r < 9; r++) ...[
                if (r == 7) Gap.s,
                Row(
                  children: [for (var c = 1; c <= _groups; c++) square(r, c)],
                ),
              ],
            ],
          ),
        ),
      ],
    );
  }
}

class _Element extends StatelessWidget {
  const _Element({
    required this.element,
    required this.size,
    required this.picked,
    required this.onTap,
  });

  final ChemicalElement element;
  final Size size;
  final bool picked;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final e = element;
    final scheme = Theme.of(context).colorScheme;
    final ink = picked ? scheme.onPrimary : scheme.onSurface;
    final mass = e.mass;
    return Semantics(
      container: true,
      button: true,
      selected: picked,
      label:
          '${e.name}, ${e.symbol}, number ${e.number}, '
          '${mass == null ? 'no standard mass' : 'mass $mass'}',
      excludeSemantics: true,
      onTap: onTap,
      child: SizedBox.fromSize(
        size: size,
        child: Material(
          color: picked ? scheme.primary : scheme.surfaceContainerHigh,
          shape: Border.all(color: scheme.outlineVariant, width: 0.8),
          child: InkWell(
            onTap: onTap,
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    '${e.number}',
                    style: TextStyle(fontSize: 10.5, height: 1.15, color: ink),
                  ),
                  Text(
                    e.symbol,
                    style: TextStyle(
                      fontFamily: AppTheme.displayFont,
                      fontWeight: FontWeight.w700,
                      fontSize: 17,
                      height: 1.15,
                      color: ink,
                    ),
                  ),
                  Text(
                    mass ?? '—',
                    style: TextStyle(fontSize: 11, height: 1.15, color: ink),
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

class _Detail extends StatelessWidget {
  const _Detail({required this.element});

  final ChemicalElement? element;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final e = element;
    final mass = e?.mass;
    final group = e?.group;
    return Semantics(
      container: true,
      liveRegion: true,
      child: AppCard(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 9),
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 40),
          child: Align(
            alignment: Alignment.centerLeft,
            child: e == null
                ? const Text('Tap an element for its name and mass.')
                : Text.rich(
                    TextSpan(
                      children: [
                        TextSpan(
                          text: '${e.name} (${e.symbol})\n',
                          style: TextStyle(
                            fontFamily: AppTheme.displayFont,
                            fontWeight: FontWeight.w700,
                            fontSize: 17,
                            color: scheme.primary,
                          ),
                        ),
                        TextSpan(
                          text: [
                            'Number ${e.number}',
                            mass == null ? 'no standard mass' : 'mass $mass',
                            if (group != null) 'group $group',
                            'period ${e.period}',
                          ].join(' • '),
                        ),
                      ],
                    ),
                    style: const TextStyle(height: 1.35),
                  ),
          ),
        ),
      ),
    );
  }
}
