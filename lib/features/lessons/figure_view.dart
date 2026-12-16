import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../design/widgets.dart';

/// Renders a declarative figure spec (a `figure` stimulus) as a diagram, the
/// way the SAT shows one for geometry, scatterplots, etc. The spec is
/// `{ "kind": ..., ...params }`; supported kinds: right_triangle, rect, circle,
/// box, cylinder, scatter, graph. Unknown kinds render nothing (the prompt text
/// still fully describes the problem). A `graph` is a set of labelled lines
/// on numbered axes (supply and demand, a trend over time); its `alt` text
/// says where each line runs, for screen readers.
class FigureView extends StatelessWidget {
  const FigureView({super.key, required this.figure});
  final Map<String, dynamic> figure;

  @override
  Widget build(BuildContext context) {
    final caption = figure['caption'] as String?;
    final scheme = Theme.of(context).colorScheme;
    final isGraph = figure['kind'] == 'graph';
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (caption != null)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Text(
                caption,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          Center(
            child: Semantics(
              label: figure['alt'] as String?,
              child: SizedBox(
                width: isGraph ? 300 : 248,
                height: isGraph ? 236 : 196,
                child: CustomPaint(
                  painter: _FigurePainter(
                    figure,
                    scheme.onSurface,
                    scheme.primary,
                    DefaultTextStyle.of(context).style.fontFamily,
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

double _d(Object? v, [double fallback = 0]) => v is num
    ? v.toDouble()
    : (v is String ? double.tryParse(v) ?? fallback : fallback);

String? _s(Object? v) => v?.toString();

class _FigurePainter extends CustomPainter {
  _FigurePainter(this.f, this.ink, this.accent, this.font);
  final Map<String, dynamic> f;
  final Color ink;
  final Color accent;

  /// The app's text font, so labels match the text around the figure.
  final String? font;

  late final Paint _stroke = Paint()
    ..color = ink
    ..style = PaintingStyle.stroke
    ..strokeWidth = 2;
  late final Paint _thin = Paint()
    ..color = ink
    ..style = PaintingStyle.stroke
    ..strokeWidth = 1;
  late final Paint _accentStroke = Paint()
    ..color = accent
    ..style = PaintingStyle.stroke
    ..strokeWidth = 2.5;
  late final Paint _fill = Paint()..color = accent.withValues(alpha: 0.12);

  @override
  void paint(Canvas canvas, Size size) {
    switch (f['kind'] as String? ?? '') {
      case 'right_triangle':
        _rightTriangle(canvas, size);
      case 'rect':
        _rect(canvas, size);
      case 'circle':
        _circle(canvas, size);
      case 'box':
        _box(canvas, size);
      case 'cylinder':
        _cylinder(canvas, size);
      case 'scatter':
        _scatter(canvas, size);
      case 'graph':
        _graph(canvas, size);
    }
  }

  void _label(Canvas c, String? text, Offset at, {Color? color}) {
    if (text == null || text.isEmpty) return;
    final tp = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: color ?? ink,
          fontFamily: font,
          fontSize: 13,
          fontWeight: FontWeight.w700,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    tp.paint(c, at - Offset(tp.width / 2, tp.height / 2));
  }

  Map _labels() => (f['labels'] as Map?) ?? const {};

  // Right triangle: right angle at bottom-left; base = a, vertical leg = b,
  // hypotenuse = c. Optional acute-angle label at the bottom-right vertex.
  void _rightTriangle(Canvas c, Size s) {
    final lab = _labels();
    const pad = 36.0;
    final corner = Offset(pad, s.height - pad);
    final right = Offset(s.width - pad, s.height - pad);
    const top = Offset(pad, pad);
    final path = Path()
      ..moveTo(corner.dx, corner.dy)
      ..lineTo(right.dx, right.dy)
      ..lineTo(top.dx, top.dy)
      ..close();
    c.drawPath(path, _fill);
    c.drawPath(path, _stroke);
    // right-angle square
    const m = 12.0;
    c.drawRect(Rect.fromLTWH(corner.dx, corner.dy - m, m, m), _thin);
    _label(c, _s(lab['a']), Offset((corner.dx + right.dx) / 2, corner.dy + 14));
    _label(c, _s(lab['b']), Offset(corner.dx - 16, (corner.dy + top.dy) / 2));
    _label(
      c,
      _s(lab['c']),
      Offset((right.dx + top.dx) / 2 + 10, (right.dy + top.dy) / 2 - 8),
    );
    final angle = _s(f['angle']);
    if (angle != null) _label(c, angle, Offset(right.dx - 26, right.dy - 12));
  }

  void _rect(Canvas c, Size s) {
    final lab = _labels();
    final r = Rect.fromLTWH(40, 44, s.width - 80, s.height - 92);
    c.drawRect(r, _fill);
    c.drawRect(r, _stroke);
    _label(c, _s(lab['w']), Offset(r.center.dx, r.bottom + 14));
    _label(c, _s(lab['h']), Offset(r.left - 16, r.center.dy));
  }

  void _circle(Canvas c, Size s) {
    final lab = _labels();
    final center = Offset(s.width / 2, s.height / 2);
    final radius = math.min(s.width, s.height) / 2 - 34;
    final sector = _d(f['sector']);
    if (sector > 0) {
      final sweep = sector * math.pi / 180;
      final p = Path()
        ..moveTo(center.dx, center.dy)
        ..arcTo(
          Rect.fromCircle(center: center, radius: radius),
          -math.pi / 2,
          sweep,
          false,
        )
        ..close();
      c.drawPath(p, _fill);
    }
    c.drawCircle(center, radius, _stroke);
    c.drawcircleDot(center, ink);
    // radius (or diameter) marker
    if (_s(lab['d']) != null) {
      c.drawLine(
        Offset(center.dx - radius, center.dy),
        Offset(center.dx + radius, center.dy),
        _accentStroke,
      );
      _label(c, _s(lab['d']), Offset(center.dx, center.dy - 12), color: accent);
    } else {
      c.drawLine(center, Offset(center.dx + radius, center.dy), _accentStroke);
      _label(
        c,
        _s(lab['r']) ?? 'r',
        Offset(center.dx + radius / 2, center.dy - 12),
        color: accent,
      );
    }
    if (sector > 0) {
      _label(
        c,
        _s(lab['angle']) ?? '${sector.toStringAsFixed(0)}°',
        Offset(center.dx + 16, center.dy - radius / 3),
        color: accent,
      );
    }
  }

  void _box(Canvas c, Size s) {
    final lab = _labels();
    const dx = 26.0, dy = 16.0;
    final r = Rect.fromLTWH(36, 56, s.width - 96, s.height - 104);
    // front face
    c.drawRect(r, _fill);
    c.drawRect(r, _stroke);
    final off = const Offset(dx, -dy);
    // back corners
    final tl = r.topLeft + off, tr = r.topRight + off, br = r.bottomRight + off;
    c.drawLine(r.topLeft, tl, _stroke);
    c.drawLine(r.topRight, tr, _stroke);
    c.drawLine(r.bottomRight, br, _stroke);
    c.drawLine(tl, tr, _stroke);
    c.drawLine(tr, br, _stroke);
    _label(c, _s(lab['l']), Offset(r.center.dx, r.bottom + 14));
    _label(c, _s(lab['h']), Offset(r.left - 14, r.center.dy));
    _label(c, _s(lab['w']), Offset((r.topRight.dx + tr.dx) / 2 + 8, tr.dy + 4));
  }

  void _cylinder(Canvas c, Size s) {
    final lab = _labels();
    final cx = s.width / 2;
    final rx = (s.width - 96) / 2;
    final ry = 14.0;
    final topY = 40.0;
    final botY = s.height - 40.0;
    final topRect = Rect.fromCenter(
      center: Offset(cx, topY),
      width: rx * 2,
      height: ry * 2,
    );
    final botRect = Rect.fromCenter(
      center: Offset(cx, botY),
      width: rx * 2,
      height: ry * 2,
    );
    // body
    final body = Path()
      ..moveTo(cx - rx, topY)
      ..lineTo(cx - rx, botY)
      ..arcTo(botRect, math.pi, -math.pi, false)
      ..lineTo(cx + rx, topY);
    c.drawPath(body, _fill);
    c.drawLine(Offset(cx - rx, topY), Offset(cx - rx, botY), _stroke);
    c.drawLine(Offset(cx + rx, topY), Offset(cx + rx, botY), _stroke);
    c.drawArc(botRect, 0, math.pi, false, _stroke); // front bottom
    c.drawArc(
      botRect,
      math.pi,
      math.pi,
      false,
      _thin,
    ); // back bottom (dashed-ish)
    c.drawOval(topRect, _stroke); // top ellipse
    // radius on top
    c.drawLine(Offset(cx, topY), Offset(cx + rx, topY), _accentStroke);
    _label(
      c,
      _s(lab['r']) ?? 'r',
      Offset(cx + rx / 2, topY - 12),
      color: accent,
    );
    _label(c, _s(lab['h']), Offset(cx + rx + 14, (topY + botY) / 2));
  }

  void _scatter(Canvas c, Size s) {
    final raw = (f['points'] as List?) ?? const [];
    final pts = <Offset>[];
    for (final p in raw) {
      if (p is List && p.length >= 2) {
        pts.add(Offset(_d(p[0]), _d(p[1])));
      }
    }
    const padL = 34.0, padB = 28.0, padT = 12.0, padR = 12.0;
    final plot = Rect.fromLTRB(padL, padT, s.width - padR, s.height - padB);
    // axes
    c.drawLine(plot.bottomLeft, plot.bottomRight, _stroke);
    c.drawLine(plot.topLeft, plot.bottomLeft, _stroke);
    if (pts.isEmpty) return;
    final xs = pts.map((p) => p.dx), ys = pts.map((p) => p.dy);
    double minX = xs.reduce(math.min), maxX = xs.reduce(math.max);
    double minY = ys.reduce(math.min), maxY = ys.reduce(math.max);
    // pad domain a touch
    final dx = (maxX - minX) == 0 ? 1 : (maxX - minX) * 0.1;
    final dy = (maxY - minY) == 0 ? 1 : (maxY - minY) * 0.1;
    minX -= dx;
    maxX += dx;
    minY -= dy;
    maxY += dy;
    Offset toPx(double x, double y) => Offset(
      plot.left + (x - minX) / (maxX - minX) * plot.width,
      plot.bottom - (y - minY) / (maxY - minY) * plot.height,
    );
    final dot = Paint()..color = accent;
    for (final p in pts) {
      c.drawCircle(toPx(p.dx, p.dy), 3.5, dot);
    }
    final line = f['line'] as Map?;
    if (line != null) {
      final m = _d(line['m']), b = _d(line['b']);
      c.drawLine(
        toPx(minX, m * minX + b),
        toPx(maxX, m * maxX + b),
        _accentStroke,
      );
    }
    _label(c, _s(f['xlabel']), Offset(plot.center.dx, s.height - 8));
  }

  /// Small text for tick numbers and line names. [anchor] says which point of
  /// the text sits at [at]: -1 its left edge, 0 its centre, 1 its right edge.
  void _small(
    Canvas c,
    String text,
    Offset at, {
    int anchor = 0,
    Color? color,
    bool bold = false,
  }) {
    final tp = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: color ?? ink,
          fontFamily: font,
          fontSize: bold ? 12.5 : 10.5,
          fontWeight: bold ? FontWeight.w700 : FontWeight.w500,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    final dx = anchor < 0 ? 0.0 : (anchor > 0 ? tp.width : tp.width / 2);
    tp.paint(c, at - Offset(dx, tp.height / 2));
  }

  void _dashed(Canvas c, Offset a, Offset b, Paint paint) {
    final length = (b - a).distance;
    if (length == 0) return;
    final step = (b - a) / length;
    for (var d = 0.0; d < length; d += 9) {
      c.drawLine(a + step * d, a + step * math.min(d + 5, length), paint);
    }
  }

  static String _tick(Object? v) {
    if (v is num) {
      return v == v.roundToDouble() ? v.round().toString() : v.toString();
    }
    return v?.toString() ?? '';
  }

  /// Labelled lines on numbered axes: `lines` (each `label`, `points`,
  /// optional `dashed`), `points` (`x`, `y`, `label`), `guides` (dashed drops
  /// from a point to both axes), `hlines`/`vlines` (dashed reference lines),
  /// `x_ticks`/`y_ticks`, `x_label`/`y_label`, `x_max`/`y_max`.
  void _graph(Canvas c, Size s) {
    final xMin = _d(f['x_min']), yMin = _d(f['y_min']);
    final xMax = _d(f['x_max'], 10), yMax = _d(f['y_max'], 10);
    const padL = 44.0, padB = 40.0, padT = 14.0, padR = 36.0;
    final plot = Rect.fromLTRB(padL, padT, s.width - padR, s.height - padB);
    Offset toPx(double x, double y) => Offset(
      plot.left + (x - xMin) / (xMax - xMin) * plot.width,
      plot.bottom - (y - yMin) / (yMax - yMin) * plot.height,
    );
    final faint = Paint()
      ..color = ink.withValues(alpha: 0.13)
      ..strokeWidth = 1;
    final dash = Paint()
      ..color = ink.withValues(alpha: 0.7)
      ..strokeWidth = 1.2;
    for (final t in (f['x_ticks'] as List?) ?? const []) {
      final p = toPx(_d(t), yMin);
      c.drawLine(Offset(p.dx, plot.top), p, faint);
      _small(c, _tick(t), Offset(p.dx, plot.bottom + 10));
    }
    for (final t in (f['y_ticks'] as List?) ?? const []) {
      final p = toPx(xMin, _d(t));
      c.drawLine(p, Offset(plot.right, p.dy), faint);
      _small(c, _tick(t), Offset(plot.left - 6, p.dy), anchor: 1);
    }
    c.drawLine(plot.bottomLeft, plot.bottomRight, _stroke);
    c.drawLine(plot.topLeft, plot.bottomLeft, _stroke);
    for (final h in (f['hlines'] as List?) ?? const []) {
      final m = h as Map;
      final a = toPx(xMin, _d(m['y']));
      _dashed(c, a, Offset(plot.right, a.dy), dash);
      _small(
        c,
        _s(m['label']) ?? '',
        Offset(plot.right + 4, a.dy),
        anchor: -1,
        bold: true,
      );
    }
    for (final v in (f['vlines'] as List?) ?? const []) {
      final m = v as Map;
      final a = toPx(_d(m['x']), yMin);
      _dashed(c, a, Offset(a.dx, plot.top), dash);
      _small(c, _s(m['label']) ?? '', Offset(a.dx, plot.top - 7), bold: true);
    }
    for (final g in (f['guides'] as List?) ?? const []) {
      final m = g as Map;
      final p = toPx(_d(m['x']), _d(m['y']));
      _dashed(c, Offset(plot.left, p.dy), p, dash);
      _dashed(c, Offset(p.dx, plot.bottom), p, dash);
    }
    // Each line has its own colour and its name at its end, so colour is
    // never the only way to tell two lines apart.
    final colors = [
      accent,
      ink,
      const Color(0xFFB45309),
      const Color(0xFF0F766E),
    ];
    var i = 0;
    for (final l in (f['lines'] as List?) ?? const []) {
      final m = l as Map;
      final pts = [
        for (final p in (m['points'] as List?) ?? const [])
          if (p is List && p.length >= 2) toPx(_d(p[0]), _d(p[1])),
      ];
      if (pts.length < 2) continue;
      final paint = Paint()
        ..color = colors[i % colors.length]
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.6
        ..strokeCap = StrokeCap.round;
      for (var k = 1; k < pts.length; k++) {
        if (m['dashed'] == true) {
          _dashed(c, pts[k - 1], pts[k], paint);
        } else {
          c.drawLine(pts[k - 1], pts[k], paint);
        }
      }
      final atStart = m['label_at'] == 'start';
      final end = atStart ? pts.first : pts.last;
      // a line that ends on the bottom axis, short of the right edge, has
      // its name lifted clear of the tick numbers
      final onFloor = end.dy >= plot.bottom - 1 && end.dx < plot.right - 1;
      _small(
        c,
        _s(m['label']) ?? '',
        end + Offset(atStart ? -5 : (onFloor ? 7 : 5), onFloor ? -10 : 0),
        anchor: atStart ? 1 : -1,
        color: paint.color,
        bold: true,
      );
      i++;
    }
    final dot = Paint()..color = ink;
    for (final p in (f['points'] as List?) ?? const []) {
      final m = p as Map;
      final at = toPx(_d(m['x']), _d(m['y']));
      c.drawCircle(at, 4, dot);
      _small(
        c,
        _s(m['label']) ?? '',
        at + const Offset(7, -9),
        anchor: -1,
        bold: true,
      );
    }
    _label(c, _s(f['x_label']), Offset(plot.center.dx, s.height - 9));
    final yLabel = _s(f['y_label']);
    if (yLabel != null) {
      c.save();
      c.translate(10, plot.center.dy);
      c.rotate(-math.pi / 2);
      _label(c, yLabel, Offset.zero);
      c.restore();
    }
  }

  @override
  bool shouldRepaint(covariant _FigurePainter old) => old.f != f;
}

extension _Dot on Canvas {
  void drawcircleDot(Offset center, Color color) =>
      drawCircle(center, 2.5, Paint()..color = color);
}
