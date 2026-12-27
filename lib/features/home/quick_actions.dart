import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';

/// One Home shortcut: an icon in its own accent colour, a label and an
/// optional count [badge].
class QuickAction {
  const QuickAction({
    required this.icon,
    required this.label,
    required this.color,
    this.badge,
    this.semanticLabel,
    this.onTap,
  });

  final IconData icon;
  final String label;
  final Color color;
  final String? badge;

  /// Spoken instead of [label] + [badge] ("Review, 3 due").
  final String? semanticLabel;

  /// Null disables (and dims) the shortcut.
  final VoidCallback? onTap;
}

/// The Home shortcut grid. At the default text size it is a compact
/// four-across launcher (icon over label); as the text grows it becomes two
/// and then one wide tile per row, so labels like "Placement check" never
/// shrink or clip.
class QuickActions extends StatelessWidget {
  const QuickActions({super.key, required this.actions});
  final List<QuickAction> actions;

  @override
  Widget build(BuildContext context) {
    final scale = MediaQuery.textScalerOf(context).scale(10) / 10;
    final perRow = scale <= 1.1
        ? 4
        : scale <= 1.3
        ? 2
        : 1;
    final rows = <Widget>[];
    for (var i = 0; i < actions.length; i += perRow) {
      if (i > 0) rows.add(Gap.s);
      if (i > 0 && i == actions.length - 1) {
        // One left over gets the whole row, not a corner of it.
        rows.add(_QuickActionTile(action: actions[i], stacked: false));
        break;
      }
      final cells = <Widget>[
        for (var j = i; j < i + perRow; j++) ...[
          if (j > i) Gap.s,
          Expanded(
            child: j < actions.length
                ? _QuickActionTile(action: actions[j], stacked: perRow == 4)
                : const SizedBox.shrink(),
          ),
        ],
      ];
      rows.add(
        perRow == 1
            ? _QuickActionTile(action: actions[i], stacked: false)
            // Tiles in a row share the tallest one's height.
            : IntrinsicHeight(
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: cells,
                ),
              ),
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: rows,
    );
  }
}

class _QuickActionTile extends StatelessWidget {
  const _QuickActionTile({required this.action, required this.stacked});
  final QuickAction action;

  /// Icon above the label (the four-across grid) rather than beside it.
  final bool stacked;

  @override
  Widget build(BuildContext context) {
    final a = action;
    final icon = Badge(
      isLabelVisible: a.badge != null,
      backgroundColor: AppColors.of(context).incorrectFill,
      textColor: Colors.white,
      label: Text(a.badge ?? ''),
      child: IconBadge(icon: a.icon, color: a.color, size: stacked ? 44 : 36),
    );
    const labelStyle = TextStyle(
      fontFamily: AppTheme.displayFont,
      fontWeight: FontWeight.w600,
    );
    return Semantics(
      container: true,
      button: true,
      enabled: a.onTap != null,
      label: a.semanticLabel ?? a.label,
      excludeSemantics: true,
      onTap: a.onTap,
      child: Opacity(
        opacity: a.onTap == null ? 0.5 : 1,
        child: AppCard(
          onTap: a.onTap,
          padding: stacked
              ? const EdgeInsets.fromLTRB(4, 12, 4, 8)
              : const EdgeInsets.all(12),
          child: stacked
              ? Column(
                  children: [
                    icon,
                    const SizedBox(height: 8),
                    Text(
                      a.label,
                      maxLines: 2,
                      textAlign: TextAlign.center,
                      overflow: TextOverflow.ellipsis,
                      style: labelStyle.copyWith(fontSize: 12.5, height: 1.15),
                    ),
                  ],
                )
              : Row(
                  children: [
                    icon,
                    const SizedBox(width: 10),
                    Expanded(
                      // Shrink a long label to fit a half-width tile rather
                      // than ellipsizing it. (At the largest text sizes the
                      // tiles go one per row, so this never shrinks below the
                      // user's size.)
                      child: FittedBox(
                        fit: BoxFit.scaleDown,
                        alignment: Alignment.centerLeft,
                        child: Text(a.label, maxLines: 1, style: labelStyle),
                      ),
                    ),
                  ],
                ),
        ),
      ),
    );
  }
}
