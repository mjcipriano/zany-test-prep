import 'dart:ui' show lerpDouble;

import 'package:flutter/material.dart';

/// A rounded rectangle with a darker band along its bottom edge: the "ledge"
/// that makes buttons and cards look like chunky, pressable tiles.
///
/// The band is painted inside the shape, over the bottom [ledge] logical
/// pixels of the surface, so whatever uses this border should keep that much
/// bottom padding free. [ledgeColor] is usually a translucent black, which
/// darkens any fill it sits on (a green "Continue" button gets a dark green
/// ledge with no extra colour maths).
class LedgeBorder extends RoundedRectangleBorder {
  const LedgeBorder({
    super.side,
    super.borderRadius,
    this.ledge = 4,
    this.ledgeColor = const Color(0x2E000000),
  });

  /// Height of the band in logical pixels; 0 draws a plain rounded rectangle.
  final double ledge;

  final Color ledgeColor;

  @override
  void paint(Canvas canvas, Rect rect, {TextDirection? textDirection}) {
    if (ledge > 0 && ledgeColor.a > 0) {
      // The band is the shape minus the same shape moved up by [ledge]:
      // clip to the shape, then fill everything outside the moved copy.
      final outer = borderRadius.resolve(textDirection).toRRect(rect);
      canvas
        ..save()
        ..clipRRect(outer)
        ..drawDRRect(
          RRect.fromRectAndRadius(rect.inflate(ledge + 1), Radius.zero),
          outer.shift(Offset(0, -ledge)),
          Paint()..color = ledgeColor,
        )
        ..restore();
    }
    super.paint(canvas, rect, textDirection: textDirection);
  }

  @override
  LedgeBorder copyWith({
    BorderSide? side,
    BorderRadiusGeometry? borderRadius,
    double? ledge,
    Color? ledgeColor,
  }) => LedgeBorder(
    side: side ?? this.side,
    borderRadius: borderRadius ?? this.borderRadius,
    ledge: ledge ?? this.ledge,
    ledgeColor: ledgeColor ?? this.ledgeColor,
  );

  @override
  ShapeBorder scale(double t) => LedgeBorder(
    side: side.scale(t),
    borderRadius: borderRadius * t,
    ledge: ledge * t,
    ledgeColor: ledgeColor,
  );

  @override
  ShapeBorder? lerpFrom(ShapeBorder? a, double t) =>
      a is LedgeBorder ? _lerp(a, this, t) : super.lerpFrom(a, t);

  @override
  ShapeBorder? lerpTo(ShapeBorder? b, double t) =>
      b is LedgeBorder ? _lerp(this, b, t) : super.lerpTo(b, t);

  static LedgeBorder _lerp(LedgeBorder a, LedgeBorder b, double t) =>
      LedgeBorder(
        side: BorderSide.lerp(a.side, b.side, t),
        borderRadius: BorderRadiusGeometry.lerp(
          a.borderRadius,
          b.borderRadius,
          t,
        )!,
        ledge: lerpDouble(a.ledge, b.ledge, t)!,
        ledgeColor: Color.lerp(a.ledgeColor, b.ledgeColor, t)!,
      );

  @override
  bool operator ==(Object other) =>
      other is LedgeBorder &&
      other.side == side &&
      other.borderRadius == borderRadius &&
      other.ledge == ledge &&
      other.ledgeColor == ledgeColor;

  @override
  int get hashCode => Object.hash(side, borderRadius, ledge, ledgeColor);
}
