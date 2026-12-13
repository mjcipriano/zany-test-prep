import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'ledge_border.dart';
import 'motion.dart';
import 'theme.dart';

export 'brand.dart';
export 'motion.dart';

/// A rounded surface card used across the app: a white (or [color]) tile
/// with an outline and a slightly heavier bottom edge. Tappable cards
/// ([onTap]) get a deeper ledge so they read as buttons.
class AppCard extends StatelessWidget {
  const AppCard({
    super.key,
    required this.child,
    this.padding,
    this.color,
    this.borderColor,
    this.onTap,
  });

  final Widget child;
  final EdgeInsetsGeometry? padding;

  /// Fill colour; defaults to the theme's card surface. Coloured and tinted
  /// cards drop the outline and darken their own bottom edge instead.
  final Color? color;

  /// A heavier outline and ledge in this colour, e.g. to mark the selected
  /// card in a group.
  final Color? borderColor;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.of(context);
    final radius = BorderRadius.circular(AppTheme.cardRadius);
    final ledge = onTap != null ? 4.0 : 3.0;
    final plain = color == null || color == colors.card;
    final outline = borderColor ?? (plain ? colors.border : null);
    return PressScale(
      enabled: onTap != null,
      child: _surface(colors, radius, ledge, outline),
    );
  }

  Widget _surface(
    AppColors colors,
    BorderRadius radius,
    double ledge,
    Color? outline,
  ) {
    return Material(
      color: color ?? colors.card,
      clipBehavior: Clip.antiAlias,
      shape: LedgeBorder(
        side: outline == null
            ? BorderSide.none
            : BorderSide(color: outline, width: borderColor == null ? 1.5 : 2),
        borderRadius: radius,
        ledge: ledge,
        ledgeColor: outline ?? const Color(0x24000000),
      ),
      child: InkWell(
        onTap: onTap,
        child: Padding(
          // Keep the content clear of the ledge painted over the bottom edge.
          padding: (padding ?? const EdgeInsets.all(16)).add(
            EdgeInsets.only(bottom: ledge),
          ),
          child: child,
        ),
      ),
    );
  }
}

/// Shrinks its child a touch while a finger is down on it, so buttons and
/// tiles feel pressed. It only watches the pointer; taps still go to the
/// child. Still when the system asks for no animation.
class PressScale extends StatefulWidget {
  const PressScale({super.key, required this.child, this.enabled = true});

  final Widget child;

  /// False for a control that cannot be tapped, which should not react.
  final bool enabled;

  @override
  State<PressScale> createState() => _PressScaleState();
}

class _PressScaleState extends State<PressScale> {
  bool _down = false;

  void _set(bool down) {
    if (_down != down && mounted) setState(() => _down = down);
  }

  @override
  Widget build(BuildContext context) {
    // Always the same widgets, so enabling or disabling never rebuilds the
    // child from scratch (which would cut short its own transitions).
    final active = widget.enabled && !context.reduceMotion;
    return Listener(
      onPointerDown: active ? (_) => _set(true) : null,
      onPointerUp: (_) => _set(false),
      onPointerCancel: (_) => _set(false),
      child: AnimatedScale(
        scale: _down && active ? 0.97 : 1,
        duration: const Duration(milliseconds: 90),
        curve: Curves.easeOut,
        child: widget.child,
      ),
    );
  }
}

/// A rounded-square icon tile in an accent [color]: tinted by default, or a
/// solid fill with a white icon when [solid] is set.
class IconBadge extends StatelessWidget {
  const IconBadge({
    super.key,
    required this.icon,
    required this.color,
    this.size = 44,
    this.solid = false,
    this.semanticLabel,
  });

  final IconData icon;
  final Color color;
  final double size;
  final bool solid;
  final String? semanticLabel;

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.of(context);
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: solid
            ? colors.fillFor(color)
            : color.withValues(alpha: AppColors.tintAlpha),
        borderRadius: BorderRadius.circular(size * 0.32),
      ),
      child: Icon(
        icon,
        size: size * 0.55,
        semanticLabel: semanticLabel,
        color: solid ? Colors.white : colors.textOn(color, minRatio: 3),
      ),
    );
  }
}

/// A small icon + value chip (streak, XP, level). The accent [color] tints
/// the chip; the icon and value use its readable variant
/// ([AppColors.textOn]). On a brand panel pass [onColor] instead: the chip
/// becomes a dark inset with the icon in [color] and the value in [onColor].
/// Screen readers hear [semanticLabel] (e.g. "12 day streak") instead of the
/// bare number.
class StatPill extends StatelessWidget {
  const StatPill({
    super.key,
    required this.icon,
    required this.value,
    required this.color,
    this.onColor,
    this.semanticLabel,
  });

  final IconData icon;
  final String value;
  final Color color;
  final Color? onColor;
  final String? semanticLabel;

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.of(context);
    final fg = onColor ?? colors.textOn(color);
    return Semantics(
      label: semanticLabel,
      excludeSemantics: semanticLabel != null,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: BoxDecoration(
          color: onColor != null
              ? colors.heroInset
              : color.withValues(alpha: 0.14),
          borderRadius: BorderRadius.circular(14),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(icon, color: onColor != null ? color : fg, size: 20),
            const SizedBox(width: 6),
            Flexible(
              child: Text(
                value,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                  fontFamily: AppTheme.displayFont,
                  fontWeight: FontWeight.w700,
                  fontSize: 15,
                  color: fg,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// An animated XP/progress bar that fills toward [value] (0..1).
class ProgressBar extends StatelessWidget {
  const ProgressBar({
    super.key,
    required this.value,
    this.color,
    this.trackColor,
    this.height = 14,
    this.animate = true,
    this.semanticLabel,
    this.semanticValue,
  });

  final double value;
  final Color? color;

  /// The unfilled part; defaults to the theme's muted surface.
  final Color? trackColor;
  final double height;
  final bool animate;

  /// What the bar measures ("Daily goal"), read by screen readers.
  final String? semanticLabel;

  /// The value as words ("40 of 50 XP"); defaults to a percentage.
  final String? semanticValue;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final c = color ?? scheme.primary;
    final v = value.isNaN ? 0.0 : value.clamp(0.0, 1.0);
    // Reduce motion: fill instantly when the system asks for no animations.
    final animate = this.animate && !context.reduceMotion;
    return Semantics(
      container: true,
      label: semanticLabel,
      value: semanticValue ?? '${(v * 100).round()}%',
      excludeSemantics: true,
      child: _bar(trackColor ?? scheme.surfaceContainerHighest, c, v, animate),
    );
  }

  Widget _bar(Color track, Color c, double v, bool animate) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(height),
      child: Stack(
        children: [
          Container(height: height, color: track),
          TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: v),
            duration: animate
                ? const Duration(milliseconds: 600)
                : Duration.zero,
            curve: Curves.easeOutCubic,
            builder: (context, v, _) => FractionallySizedBox(
              widthFactor: v,
              child: Container(
                height: height,
                decoration: BoxDecoration(
                  color: c,
                  borderRadius: BorderRadius.circular(height),
                ),
                // A soft highlight along the top, like a glossy candy bar.
                alignment: Alignment.topCenter,
                padding: EdgeInsets.fromLTRB(
                  height * 0.5,
                  height * 0.22,
                  height * 0.5,
                  0,
                ),
                child: Container(
                  height: height * 0.22,
                  decoration: BoxDecoration(
                    color: const Color(0x4DFFFFFF),
                    borderRadius: BorderRadius.circular(height),
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Section label used above grouped content.
class SectionLabel extends StatelessWidget {
  const SectionLabel(this.text, {super.key, this.trailing, this.color});
  final String text;
  final Widget? trailing;

  /// An accent bar drawn before the label (e.g. the domain's path colour).
  final Color? color;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8, top: 8),
      child: Row(
        children: [
          if (color != null) ...[
            Container(
              width: 6,
              height: 18,
              decoration: BoxDecoration(
                color: color,
                borderRadius: BorderRadius.circular(3),
              ),
            ),
            const SizedBox(width: 8),
          ],
          Expanded(
            child: Text(
              text.toUpperCase(),
              style: Theme.of(context).textTheme.labelLarge?.copyWith(
                letterSpacing: 1.2,
                fontWeight: FontWeight.w700,
                color: Theme.of(context).colorScheme.onSurfaceVariant,
              ),
            ),
          ),
          if (trailing != null) trailing!,
        ],
      ),
    );
  }
}

/// Row of crown/star icons (0-3) for lesson mastery, read as "2 of 3 stars".
class CrownRow extends StatelessWidget {
  const CrownRow({super.key, required this.stars, this.size = 18});
  final int stars;
  final double size;

  @override
  Widget build(BuildContext context) {
    final gold = AppColors.of(context).textOn(AppTheme.xpGold, minRatio: 3);
    return Semantics(
      label: '$stars of 3 stars',
      excludeSemantics: true,
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: List.generate(3, (i) {
          final filled = i < stars;
          return Icon(
            filled ? Icons.star_rounded : Icons.star_outline_rounded,
            size: size,
            color: filled ? gold : Theme.of(context).colorScheme.outline,
          );
        }),
      ),
    );
  }
}

/// The solid brand panel behind headline content (Home's stats, the lesson
/// summary's score). Text and icons inside default to the colour that reads
/// on it ([AppColors.onHero]).
class HeroPanel extends StatelessWidget {
  const HeroPanel({super.key, required this.child, this.padding});

  final Widget child;
  final EdgeInsetsGeometry? padding;

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.of(context);
    return Material(
      color: colors.hero,
      clipBehavior: Clip.antiAlias,
      shape: const LedgeBorder(
        borderRadius: BorderRadius.all(Radius.circular(28)),
        ledge: 5,
      ),
      child: CustomPaint(
        painter: const _HeroBubbles(),
        child: Padding(
          padding: (padding ?? const EdgeInsets.all(18)).add(
            const EdgeInsets.only(bottom: 5),
          ),
          child: DefaultTextStyle.merge(
            style: TextStyle(color: colors.onHero),
            child: IconTheme.merge(
              data: IconThemeData(color: colors.onHero),
              child: child,
            ),
          ),
        ),
      ),
    );
  }
}

/// Faint bubbles in the corners of a [HeroPanel]: enough to keep the flat
/// colour from looking empty, light enough to leave text contrast alone.
class _HeroBubbles extends CustomPainter {
  const _HeroBubbles();

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()..color = const Color(0x12FFFFFF);
    final r = math.min(size.width, size.height);
    canvas
      ..drawCircle(Offset(size.width - r * 0.1, r * 0.05), r * 0.42, paint)
      ..drawCircle(Offset(size.width - r * 0.55, -r * 0.2), r * 0.3, paint)
      ..drawCircle(Offset(r * 0.02, size.height + r * 0.1), r * 0.36, paint);
  }

  @override
  bool shouldRepaint(_HeroBubbles oldDelegate) => false;
}
