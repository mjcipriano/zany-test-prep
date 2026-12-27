import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../domain/models/formula.dart';
import '../lessons/figures/figure_ink.dart';
import 'formula_layout.dart';

/// A labelled drawing of a plane figure or a solid, for the geometry part of
/// a reference sheet. It grows with the text size up to a point.
class ShapeDrawing extends StatelessWidget {
  const ShapeDrawing(this.shape, {super.key});

  final String shape;

  /// What each drawing shows, for a screen reader. Also the list of shapes a
  /// sheet may ask for.
  static const descriptions = {
    'circle': 'Circle with radius r.',
    'rectangle': 'Rectangle with length l and width w.',
    'rectangle_bh': 'Rectangle with base b and height h.',
    'triangle': 'Triangle with base b and height h.',
    'right_triangle':
        'Right triangle. The sides a and b meet at the right angle, and c is '
        'the long side.',
    'right_triangle_angle':
        'Right triangle. The sides a and b meet at the right angle, c is the '
        'long side, and theta is the angle between b and c.',
    'triangle_30_60_90':
        'Right triangle with angles of 30, 60 and 90 degrees. The side across '
        'from 30 degrees is x, across from 60 degrees x times the square root '
        'of 3, and the long side is 2 x.',
    'triangle_45_45_90':
        'Right triangle with two angles of 45 degrees. The two short sides are '
        's and the long side is s times the square root of 2.',
    'box': 'Box with length l, width w and height h.',
    'cube': 'Cube with side s.',
    'cylinder': 'Cylinder with radius r and height h.',
    'cylinder_long': 'Cylinder with radius r and length l.',
    'sphere': 'Sphere with radius r.',
    'arc':
        'Part of a circle with radius r. The angle theta at the center cuts '
        'off the arc s.',
    'cone': 'Cone with radius r and height h.',
    'pyramid':
        'Pyramid on a rectangle with length l and width w. Its height is h.',
  };

  static const _width = 124.0, _height = 100.0;

  /// How much larger than at the default text size the drawing is.
  static double growth(BuildContext context) =>
      (MediaQuery.textScalerOf(context).scale(10) / 10).clamp(1.0, 1.7);

  @override
  Widget build(BuildContext context) {
    final k = growth(context);
    return Semantics(
      image: true,
      label: descriptions[shape],
      child: SizedBox(
        width: _width * k,
        height: _height * k,
        child: CustomPaint(
          painter: _ShapePainter(
            shape,
            FigureInk.of(context),
            DefaultTextStyle.of(context).style,
          ),
        ),
      ),
    );
  }
}

class _ShapePainter extends CustomPainter {
  _ShapePainter(this.shape, this.ink, this.text);

  final String shape;
  final FigureInk ink;
  final TextStyle text;

  late Canvas _c;

  Paint get _edge => Paint()
    ..color = ink.accent
    ..style = PaintingStyle.stroke
    ..strokeWidth = 2
    ..strokeJoin = StrokeJoin.round
    ..strokeCap = StrokeCap.round;
  Paint get _fill => Paint()..color = ink.accent.withValues(alpha: 0.12);
  Paint get _measure => Paint()
    ..color = ink.muted
    ..style = PaintingStyle.stroke
    ..strokeWidth = 1.4;

  void _poly(List<Offset> points, {bool fill = true}) {
    final path = Path()..addPolygon(points, true);
    if (fill) _c.drawPath(path, _fill);
    _c.drawPath(path, _edge);
  }

  void _line(Offset a, Offset b) => _c.drawLine(a, b, _edge);

  void _dashed(Offset a, Offset b, [Paint? paint]) {
    final length = (b - a).distance;
    final step = (b - a) / length;
    for (var d = 0.0; d < length; d += 7) {
      final end = math.min(d + 4, length);
      _c.drawLine(a + step * d, a + step * end, paint ?? _measure);
    }
  }

  /// A dashed arc of an ellipse: the hidden half of a round base.
  void _dashedArc(Rect r, double from, double sweep) {
    const steps = 9;
    for (var i = 0; i < steps; i++) {
      final start = from + sweep * (i + 0.2) / steps;
      _c.drawArc(r, start, sweep * 0.6 / steps, false, _measure);
    }
  }

  void _corner(Offset at, Offset alongX, Offset alongY) => _c.drawPath(
    Path()
      ..moveTo((at + alongX).dx, (at + alongX).dy)
      ..lineTo((at + alongX + alongY).dx, (at + alongX + alongY).dy)
      ..lineTo((at + alongY).dx, (at + alongY).dy),
    _measure,
  );

  /// Writes [markup] centred on [at].
  void _label(String markup, Offset at, {double size = 14.5}) {
    final layout = FormulaLayout(
      parseMath(markup),
      size: size,
      style: formulaStyle(
        text.copyWith(color: ink.ink, fontWeight: FontWeight.w500),
      ),
    )..fit(double.infinity);
    final box = layout.extent;
    layout.paint(_c, at - Offset(box.width / 2, box.height / 2));
    layout.dispose();
  }

  void _dot(Offset at) => _c.drawCircle(at, 2.4, Paint()..color = ink.accent);

  @override
  void paint(Canvas canvas, Size size) {
    canvas.save();
    canvas.scale(size.width / ShapeDrawing._width);
    _c = canvas;
    switch (shape) {
      case 'circle':
        const at = Offset(62, 50);
        canvas.drawCircle(at, 42, _fill);
        canvas.drawCircle(at, 42, _edge);
        canvas.drawLine(at, at + const Offset(42, 0), _measure);
        _dot(at);
        _label('r', at + const Offset(21, -11));
      case 'arc':
        const at = Offset(56, 74);
        const radius = 58.0, sweep = 1.1;
        final from = -math.pi / 2 - 0.3;
        Offset point(double angle, [double r = radius]) =>
            at + Offset(math.cos(angle), math.sin(angle)) * r;
        final round = Rect.fromCircle(center: at, radius: radius);
        canvas.drawPath(
          Path()
            ..moveTo(at.dx, at.dy)
            ..arcTo(round, from, sweep, false)
            ..close(),
          _fill,
        );
        _line(at, point(from));
        _line(at, point(from + sweep));
        canvas.drawArc(round, from, sweep, false, _edge);
        for (final (start, length) in [
          (from - 0.75, 0.75),
          (from + sweep, 0.75),
        ]) {
          _dashedArc(round, start, length);
        }
        canvas.drawArc(
          Rect.fromCircle(center: at, radius: 18),
          from,
          sweep,
          false,
          _measure,
        );
        _dot(at);
        _label('θ', point(from + sweep / 2, 28), size: 13);
        _label('s', point(from + sweep / 2, radius + 10));
        _label('r', point(from + sweep + 0.24, 34));
      case 'rectangle' || 'rectangle_bh':
        const r = Rect.fromLTRB(10, 22, 100, 76);
        canvas.drawRect(r, _fill);
        canvas.drawRect(r, _edge);
        final base = shape == 'rectangle_bh';
        _label(base ? 'b' : 'ℓ', const Offset(55, 88));
        _label(base ? 'h' : 'w', const Offset(111, 49));
      case 'triangle':
        const a = Offset(8, 82), b = Offset(114, 82), top = Offset(74, 14);
        _poly([a, b, top]);
        _dashed(top, const Offset(74, 82));
        _corner(const Offset(74, 82), const Offset(-8, 0), const Offset(0, -8));
        _label('h', const Offset(64, 55));
        _label('b', const Offset(61, 92));
      case 'right_triangle' || 'right_triangle_angle':
        const a = Offset(14, 82), b = Offset(108, 82), top = Offset(108, 18);
        _poly([a, b, top]);
        _corner(b, const Offset(-9, 0), const Offset(0, -9));
        if (shape == 'right_triangle_angle') {
          canvas.drawArc(
            Rect.fromCircle(center: a, radius: 24),
            -math.atan2(64, 94),
            math.atan2(64, 94),
            false,
            _measure,
          );
          _label('θ', const Offset(47, 72), size: 13);
        }
        _label('a', const Offset(117, 52));
        _label('b', const Offset(62, 92));
        _label('c', const Offset(54, 42));
      case 'triangle_30_60_90':
        // Long leg along the bottom: 30° at the left, 60° at the top.
        const a = Offset(6, 80), b = Offset(110, 80), top = Offset(110, 20);
        _poly([a, b, top]);
        _corner(b, const Offset(-9, 0), const Offset(0, -9));
        _label('30°', const Offset(41, 72), size: 12);
        _label('60°', const Offset(98, 40), size: 12);
        _label('x', const Offset(118, 52));
        _label(r'x\sqrt{3}', const Offset(60, 91));
        _label('2x', const Offset(50, 39));
      case 'triangle_45_45_90':
        const a = Offset(22, 82), b = Offset(92, 82), top = Offset(92, 12);
        _poly([a, b, top]);
        _corner(b, const Offset(-9, 0), const Offset(0, -9));
        _label('45°', const Offset(47, 74), size: 11);
        _label('45°', const Offset(81, 43), size: 11);
        _label('s', const Offset(102, 50));
        _label('s', const Offset(57, 92));
        _label(r's\sqrt{2}', const Offset(42, 38));
      case 'box':
        _solidBox(const Offset(8, 34), 76, 46, const Offset(24, -20));
        _label('ℓ', const Offset(46, 91));
        _label('w', const Offset(104, 78));
        _label('h', const Offset(118, 38));
      case 'cube':
        _solidBox(const Offset(20, 34), 54, 54, const Offset(22, -20));
        _label('s', const Offset(47, 95), size: 14);
        _label('s', const Offset(94, 84));
        _label('s', const Offset(106, 42));
      case 'cylinder' || 'cylinder_long':
        const top = Rect.fromLTRB(26, 4, 90, 34);
        final base = top.translate(0, 60);
        canvas.drawPath(
          Path()
            ..moveTo(top.left, top.center.dy)
            ..lineTo(base.left, base.center.dy)
            ..arcTo(base, math.pi, -math.pi, false)
            ..lineTo(top.right, top.center.dy)
            ..arcTo(top, 0, -math.pi, false)
            ..close(),
          _fill,
        );
        canvas.drawOval(top, _edge);
        _line(top.centerLeft, base.centerLeft);
        _line(top.centerRight, base.centerRight);
        canvas.drawArc(base, 0, math.pi, false, _edge);
        _dashedArc(base, math.pi, math.pi);
        canvas.drawLine(top.center, top.centerRight, _measure);
        _dot(top.center);
        _label('r', top.center + const Offset(15, 7), size: 13);
        _label(shape == 'cylinder' ? 'h' : 'ℓ', const Offset(101, 50));
      case 'sphere':
        const at = Offset(62, 50);
        canvas.drawCircle(at, 42, _fill);
        canvas.drawCircle(at, 42, _edge);
        final waist = Rect.fromCenter(center: at, width: 84, height: 24);
        canvas.drawArc(waist, 0, math.pi, false, _measure);
        _dashedArc(waist, math.pi, math.pi);
        canvas.drawLine(at, at + const Offset(27, -32), _measure);
        _dot(at);
        _label('r', at + const Offset(9, -25));
      case 'cone':
        const top = Offset(58, 8);
        const base = Rect.fromLTRB(20, 65, 96, 95);
        canvas.drawPath(
          Path()
            ..moveTo(top.dx, top.dy)
            ..lineTo(base.left, base.center.dy)
            ..arcTo(base, math.pi, -math.pi, false)
            ..close(),
          _fill,
        );
        _line(top, base.centerLeft + const Offset(0.6, -2));
        _line(top, base.centerRight + const Offset(-0.6, -2));
        canvas.drawArc(base, 0, math.pi, false, _edge);
        _dashedArc(base, math.pi, math.pi);
        _dashed(top, base.center);
        canvas.drawLine(base.center, base.centerRight, _measure);
        _dot(base.center);
        _label('h', const Offset(49, 56));
        _label('r', const Offset(77, 87), size: 13);
      case 'pyramid':
        const top = Offset(60, 8);
        const a = Offset(8, 78), b = Offset(80, 78);
        const c = Offset(112, 58), d = Offset(40, 58);
        final path = Path()..addPolygon([top, a, b, c], true);
        canvas.drawPath(path, _fill);
        canvas.drawPath(path, _edge);
        _line(top, b);
        _dashed(a, d);
        _dashed(d, c);
        _dashed(top, d);
        const middle = Offset(60, 68);
        _dashed(top, middle, _measure);
        _dot(middle);
        _label('h', const Offset(53, 47), size: 12);
        _label('ℓ', const Offset(44, 90));
        _label('w', const Offset(106, 75));
    }
    canvas.restore();
  }

  void _solidBox(Offset at, double w, double h, Offset back) {
    final front = at & Size(w, h);
    _c.drawPath(
      Path()..addPolygon([
        front.topLeft,
        front.topLeft + back,
        front.topRight + back,
        front.bottomRight + back,
        front.bottomRight,
        front.bottomLeft,
      ], true),
      _fill,
    );
    _c.drawRect(front, _edge);
    _line(front.topLeft, front.topLeft + back);
    _line(front.topRight, front.topRight + back);
    _line(front.bottomRight, front.bottomRight + back);
    _line(front.topLeft + back, front.topRight + back);
    _line(front.topRight + back, front.bottomRight + back);
    final hidden = front.bottomLeft + back;
    _dashed(front.bottomLeft, hidden);
    _dashed(hidden, front.topLeft + back);
    _dashed(hidden, front.bottomRight + back);
  }

  @override
  bool shouldRepaint(_ShapePainter old) =>
      old.shape != shape || old.ink.ink != ink.ink || old.text != text;
}
