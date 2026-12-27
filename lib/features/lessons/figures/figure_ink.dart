import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../../design/theme.dart';

/// Colours, text and small drawing helpers shared by the figure painters.
///
/// A figure never names a raw colour. It names a slot of a small palette
/// (`ink`, `accent`, `amber`, `teal`, `rose`, `muted`, `surface`) and this
/// class maps the slot to the theme. The four hues were chosen as a set, for
/// the light card and for the dark card separately, so that any two of them
/// stay apart for readers with a colour-vision deficiency; every series is
/// also named at its end or in a legend with its own dash or fill pattern.
class FigureInk {
  FigureInk({
    required this.ink,
    required this.muted,
    required this.surface,
    required this.marks,
    required this.tones,
    required this.dark,
    required this.font,
  });

  factory FigureInk.of(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final dark = scheme.brightness == Brightness.dark;
    return FigureInk(
      ink: scheme.onSurface,
      muted: scheme.onSurfaceVariant,
      surface: AppColors.of(context).card,
      dark: dark,
      font: DefaultTextStyle.of(context).style.fontFamily,
      marks: dark
          ? [
              const Color(0xFF9887EF),
              scheme.onSurface,
              const Color(0xFFD28E05),
              const Color(0xFF12A594),
              const Color(0xFFF06595),
            ]
          : [
              scheme.primary,
              scheme.onSurface,
              const Color(0xFFD97706),
              const Color(0xFF0B8F9C),
              scheme.tertiary,
            ],
      tones: dark
          ? [
              scheme.primary,
              scheme.onSurface,
              const Color(0xFFE9A63A),
              const Color(0xFF4CC9BD),
              scheme.tertiary,
            ]
          : [
              scheme.primary,
              scheme.onSurface,
              const Color(0xFFB45309),
              const Color(0xFF0F766E),
              scheme.tertiary,
            ],
    );
  }

  /// Text and outlines.
  final Color ink;

  /// Quieter text and outlines.
  final Color muted;

  /// The card the figure sits on (used to knock a gap out of a line, to fill
  /// an open point and behind a label that crosses a line).
  final Color surface;

  /// Series colours for lines, bars and fills, in a fixed order.
  final List<Color> marks;

  /// The same series as text colours (each at least 4.5:1 on the card).
  final List<Color> tones;
  final bool dark;

  /// The app's text font. A painter that leaves the family out draws boxes
  /// in headless tests.
  final String? font;

  Color get accent => marks[0];

  static const slots = ['accent', 'ink', 'amber', 'teal', 'rose'];

  /// The slot index of a palette name, or -1.
  static int slot(Object? name) => slots.indexOf(name?.toString() ?? '');

  /// The colour of a named slot for a line or a solid fill; null for `none`
  /// and for names that are not in the palette.
  Color? mark(Object? name) {
    switch (name?.toString()) {
      case 'muted':
        return muted;
      case 'surface':
        return surface;
    }
    final i = slot(name);
    return i < 0 ? null : marks[i];
  }

  /// The colour of a named slot for text.
  Color? tone(Object? name) {
    switch (name?.toString()) {
      case 'muted':
        return muted;
      case 'surface':
        return surface;
    }
    final i = slot(name);
    return i < 0 ? null : tones[i];
  }

  /// Diagonal stripes inside [path]: a second way, beside colour, to tell one
  /// shaded area from another. The stripes of neighbouring areas line up.
  void hatch(Canvas c, Path path, Color color) {
    const gap = 6.0;
    final b = path.getBounds();
    final stripe = Paint()
      ..color = color.withValues(alpha: 0.75)
      ..strokeWidth = 1.1;
    c.save();
    c.clipPath(path);
    for (
      var sum = ((b.left + b.top) / gap).floor() * gap;
      sum < b.right + b.bottom;
      sum += gap
    ) {
      c.drawLine(
        Offset(sum - b.bottom, b.bottom),
        Offset(sum - b.top, b.top),
        stripe,
      );
    }
    c.restore();
  }

  /// A soft version of a mark colour, for an area that carries text.
  Color tint(Color color) => color.withValues(alpha: dark ? 0.30 : 0.18);

  TextPainter text(
    String text, {
    double size = 12,
    bool bold = true,
    Color? color,
    double? maxWidth,
    TextAlign align = TextAlign.center,
    int? maxLines,
  }) {
    final tp = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: color ?? ink,
          fontFamily: font,
          fontSize: size,
          height: 1.15,
          fontWeight: bold ? FontWeight.w700 : FontWeight.w500,
        ),
      ),
      textAlign: align,
      textDirection: TextDirection.ltr,
      maxLines: maxLines,
      ellipsis: maxLines == null ? null : '…',
    );
    if (maxWidth == null) {
      tp.layout();
    } else {
      tp.layout(maxWidth: math.max(8, maxWidth));
    }
    return tp;
  }

  /// Lays [label] out at [size], one point smaller at a time (not below 9)
  /// until it is no wider than [maxWidth] and no taller than [maxHeight].
  TextPainter fit(
    String label, {
    required double maxWidth,
    double? maxHeight,
    double size = 12,
    bool bold = true,
    Color? color,
  }) {
    var s = size;
    while (true) {
      final tp = text(
        label,
        size: s,
        bold: bold,
        color: color,
        maxWidth: maxWidth,
      );
      final fits =
          tp.width <= maxWidth + 0.5 &&
          (maxHeight == null || tp.height <= maxHeight + 0.5) &&
          !tp.didExceedMaxLines &&
          !_splitsAWord(tp, label);
      if (fits || s <= 9) return tp;
      s -= 1;
    }
  }

  /// Whether wrapping broke inside a word (more lines than the words allow).
  static bool _splitsAWord(TextPainter tp, String label) {
    final words = label.split(RegExp(r'[\s\-/]+')).length;
    return tp.computeLineMetrics().length > words;
  }

  /// Paints [tp] centred on [at], over a patch of the card colour when
  /// [halo] is set so that a line under the text does not cut through it.
  Rect paintCentered(Canvas c, TextPainter tp, Offset at, {bool halo = false}) {
    final rect = Rect.fromCenter(
      center: at,
      width: tp.width,
      height: tp.height,
    );
    if (halo) paintHalo(c, rect);
    tp.paint(c, rect.topLeft);
    return rect;
  }

  void paintHalo(Canvas c, Rect rect) {
    c.drawRRect(
      RRect.fromRectAndRadius(
        rect.inflate(2).translate(0, -0.5),
        const Radius.circular(3),
      ),
      Paint()..color = surface.withValues(alpha: 0.88),
    );
  }

  Paint stroke(Color color, [double width = 1.8]) => Paint()
    ..color = color
    ..style = PaintingStyle.stroke
    ..strokeWidth = width
    ..strokeCap = StrokeCap.round
    ..strokeJoin = StrokeJoin.round;

  static const dashes = <String, List<double>>{
    'dashed': [5, 4],
    'dotted': [0.1, 4.5],
    'dashdot': [9, 3.5, 0.1, 3.5],
    'long': [11, 4],
  };

  /// Dash patterns in the order series take them when a legend, not a label
  /// at the line's end, names each line.
  static const dashOrder = ['solid', 'dashed', 'dashdot', 'dotted', 'long'];

  /// Strokes [path], broken into the dashes of [pattern] when one is given.
  void strokePath(Canvas c, Path path, Paint paint, [List<double>? pattern]) {
    if (pattern == null || pattern.isEmpty) {
      c.drawPath(path, paint);
      return;
    }
    for (final metric in path.computeMetrics()) {
      var d = 0.0;
      var k = 0;
      while (d < metric.length) {
        final on = pattern[k % pattern.length];
        final off = pattern[(k + 1) % pattern.length];
        c.drawPath(
          metric.extractPath(d, math.min(d + on, metric.length)),
          paint,
        );
        d += on + off;
        k += 2;
      }
    }
  }

  /// A filled arrowhead with its tip at [tip], pointing along [direction].
  void arrowHead(
    Canvas c,
    Offset tip,
    Offset direction,
    Color color, {
    double length = 8,
    double half = 3.8,
  }) {
    final d = direction.distance;
    if (d == 0) return;
    final u = direction / d;
    final n = Offset(-u.dy, u.dx);
    final base = tip - u * length;
    c.drawPath(
      Path()
        ..moveTo(tip.dx, tip.dy)
        ..lineTo(base.dx + n.dx * half, base.dy + n.dy * half)
        ..lineTo(base.dx - n.dx * half, base.dy - n.dy * half)
        ..close(),
      Paint()..color = color,
    );
  }

  /// Fills [path] in the style of series [pattern]: 0 solid, 1 tinted with
  /// diagonal stripes, 2 tinted with dots, 3 tinted with level stripes. The
  /// patterns keep bars apart for a reader who cannot tell the hues apart.
  void fillPattern(Canvas c, Path path, Color color, int pattern) {
    final bounds = path.getBounds();
    if (pattern % 4 == 0) {
      c.drawPath(path, Paint()..color = color);
      return;
    }
    c.drawPath(path, Paint()..color = tint(color));
    c.save();
    c.clipPath(path);
    final line = Paint()
      ..color = color
      ..strokeWidth = 1.3;
    switch (pattern % 4) {
      case 1:
        for (var x = bounds.left - bounds.height; x < bounds.right; x += 5.0) {
          c.drawLine(
            Offset(x, bounds.bottom),
            Offset(x + bounds.height, bounds.top),
            line,
          );
        }
      case 2:
        final dot = Paint()..color = color;
        var row = 0;
        for (var y = bounds.bottom - 2.5; y > bounds.top; y -= 4.5) {
          for (
            var x = bounds.left + (row.isEven ? 2.5 : 4.75);
            x < bounds.right;
            x += 4.5
          ) {
            c.drawCircle(Offset(x, y), 1.0, dot);
          }
          row++;
        }
      default:
        for (var y = bounds.bottom - 3; y > bounds.top; y -= 4.5) {
          c.drawLine(Offset(bounds.left, y), Offset(bounds.right, y), line);
        }
    }
    c.restore();
    c.drawPath(path, stroke(color, 1.4));
  }
}

double figNum(Object? v, [double fallback = 0]) => v is num
    ? v.toDouble()
    : (v is String ? double.tryParse(v) ?? fallback : fallback);

String? figStr(Object? v) => v?.toString();

/// A point given as `[x, y]`, or null.
Offset? figPoint(Object? v) =>
    v is List && v.length >= 2 ? Offset(figNum(v[0]), figNum(v[1])) : null;

/// A curve through [pts] that never swings past them: between two points it
/// stays between their values (a monotone cubic, after Fritsch and Carlson).
/// When the points run left to right the curve is a function of x; otherwise
/// x and y are each interpolated along the path's length.
List<Offset> smoothThrough(List<Offset> pts, {int steps = 14}) {
  final p = <Offset>[];
  for (final q in pts) {
    if (p.isEmpty || (q - p.last).distance > 1e-9) p.add(q);
  }
  if (p.length < 3) return p;
  var isFunction = true;
  for (var i = 1; i < p.length; i++) {
    if (p[i].dx <= p[i - 1].dx) isFunction = false;
  }
  final t = <double>[0];
  for (var i = 1; i < p.length; i++) {
    t.add(isFunction ? p[i].dx - p[0].dx : t.last + (p[i] - p[i - 1]).distance);
  }
  final ys = [for (final q in p) q.dy];
  final my = _slopes(t, ys);
  final xs = [for (final q in p) q.dx];
  final mx = isFunction ? null : _slopes(t, xs);
  final out = <Offset>[p.first];
  for (var i = 0; i < p.length - 1; i++) {
    final h = t[i + 1] - t[i];
    for (var k = 1; k <= steps; k++) {
      final s = k / steps;
      final y = _hermite(ys[i], ys[i + 1], my[i], my[i + 1], h, s);
      final x = mx == null
          ? xs[i] + (xs[i + 1] - xs[i]) * s
          : _hermite(xs[i], xs[i + 1], mx[i], mx[i + 1], h, s);
      out.add(Offset(x, y));
    }
  }
  return out;
}

List<double> _slopes(List<double> t, List<double> v) {
  final n = v.length;
  final d = [
    for (var i = 0; i < n - 1; i++) (v[i + 1] - v[i]) / (t[i + 1] - t[i]),
  ];
  final m = List<double>.filled(n, 0);
  m[0] = d[0];
  m[n - 1] = d[n - 2];
  for (var i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) {
      m[i] = 0;
    } else {
      final h0 = t[i] - t[i - 1], h1 = t[i + 1] - t[i];
      final w1 = 2 * h1 + h0, w2 = h1 + 2 * h0;
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
  }
  return m;
}

double _hermite(double a, double b, double ma, double mb, double h, double s) {
  final s2 = s * s, s3 = s2 * s;
  return (2 * s3 - 3 * s2 + 1) * a +
      (s3 - 2 * s2 + s) * h * ma +
      (-2 * s3 + 3 * s2) * b +
      (s3 - s2) * h * mb;
}
