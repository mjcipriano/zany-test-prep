import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'theme.dart';

/// The app's mark: a tilted violet tile with a chunky gold "Z" and an
/// orange spark.
/// Drawn in code so it stays crisp at any size and needs no image asset.
class ZanyMark extends StatelessWidget {
  const ZanyMark({super.key, this.size = 96});

  final double size;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: SizedBox.square(
        dimension: size,
        child: const CustomPaint(painter: _ZanyMarkPainter()),
      ),
    );
  }
}

class _ZanyMarkPainter extends CustomPainter {
  const _ZanyMarkPainter();

  static const _tile = AppTheme.seed;
  static const _tileEdge = Color(0xFF3B2FB8);
  static const _letter = AppTheme.xpGold;
  static const _letterEdge = Color(0xFFC98A12);

  @override
  void paint(Canvas canvas, Size size) {
    final s = size.shortestSide;
    canvas
      ..save()
      ..translate(size.width / 2, size.height / 2)
      ..rotate(-7 * math.pi / 180)
      ..translate(-s / 2, -s / 2);

    // Tile with a ledge.
    final tile = RRect.fromRectAndRadius(
      Rect.fromLTWH(s * 0.1, s * 0.08, s * 0.8, s * 0.8),
      Radius.circular(s * 0.22),
    );
    canvas
      ..drawRRect(tile.shift(Offset(0, s * 0.06)), Paint()..color = _tileEdge)
      ..drawRRect(tile, Paint()..color = _tile);

    // The Z: a filled outline with rounded joins, on its own darker shadow.
    Path z(double dy) {
      Offset p(double x, double y) => Offset(s * x, s * (y + dy));
      return Path()..addPolygon([
        p(0.30, 0.25),
        p(0.70, 0.25),
        p(0.70, 0.36),
        p(0.47, 0.60),
        p(0.70, 0.60),
        p(0.70, 0.71),
        p(0.30, 0.71),
        p(0.30, 0.60),
        p(0.53, 0.36),
        p(0.30, 0.36),
      ], true);
    }

    Paint ink(Color c) => Paint()
      ..color = c
      ..style = PaintingStyle.fill;
    Paint round(Color c) => Paint()
      ..color = c
      ..style = PaintingStyle.stroke
      ..strokeWidth = s * 0.045
      ..strokeJoin = StrokeJoin.round;
    canvas
      ..drawPath(z(0.035), ink(_letterEdge))
      ..drawPath(z(0.035), round(_letterEdge))
      ..drawPath(z(0), ink(_letter))
      ..drawPath(z(0), round(_letter));

    // A four-point spark off the top-right corner.
    final c = Offset(s * 0.87, s * 0.12);
    final r = s * 0.12;
    final spark = Path()
      ..moveTo(c.dx, c.dy - r)
      ..quadraticBezierTo(c.dx, c.dy, c.dx + r, c.dy)
      ..quadraticBezierTo(c.dx, c.dy, c.dx, c.dy + r)
      ..quadraticBezierTo(c.dx, c.dy, c.dx - r, c.dy)
      ..quadraticBezierTo(c.dx, c.dy, c.dx, c.dy - r);
    canvas
      ..drawPath(spark, Paint()..color = AppTheme.streak)
      ..restore();
  }

  @override
  bool shouldRepaint(_ZanyMarkPainter oldDelegate) => false;
}
