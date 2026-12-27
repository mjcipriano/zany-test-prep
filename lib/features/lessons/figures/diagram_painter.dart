import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'figure_ink.dart';

/// Draws a `diagram` figure: a list of `elements` on a canvas `width` by
/// `height` logical units, scaled to the room there is. Positions and sizes
/// of shapes are in those units; text sizes and line widths are in screen
/// pixels, so a label is as readable on a small phone as on a large one.
///
/// Angles are in degrees, counter-clockwise from "to the right", so 90 is up.
/// Colours are palette names (see [FigureInk]). `docs/content.md` lists the
/// element types and their keys.
class DiagramPainter extends CustomPainter {
  DiagramPainter(this.f, this.k);

  final Map<String, dynamic> f;
  final FigureInk k;

  static double _width(Map f) => math.max(1, figNum(f['width'], 300));
  static double _height(Map f) => math.max(1, figNum(f['height'], 200));

  /// The size the figure needs when [available] logical pixels are free.
  static Size sizeFor(Map<String, dynamic> f, double available) {
    final width = math.min(340.0, available);
    return Size(width, width * _height(f) / _width(f));
  }

  late double _s;

  Offset _p(Object? v, [Offset fallback = Offset.zero]) {
    final p = figPoint(v);
    return p == null ? fallback * _s : p * _s;
  }

  Offset _xy(Map m, String x, String y) =>
      Offset(figNum(m[x]), figNum(m[y])) * _s;

  double _len(Object? v, [double fallback = 0]) => figNum(v, fallback) * _s;

  static double _textSize(Object? v) {
    switch (v?.toString()) {
      case 's':
        return 10.5;
      case 'l':
        return 14;
      case 'xs':
        return 9.5;
    }
    return 12;
  }

  Paint? _strokeOf(Map m, {String fallback = 'ink', double width = 1.8}) {
    final name = figStr(m['stroke']) ?? fallback;
    final color = k.mark(name);
    if (color == null) return null;
    return k.stroke(color, figNum(m['line_width'], width));
  }

  List<double>? _dashOf(Map m) =>
      m['dashed'] == true ? FigureInk.dashes['dashed'] : null;

  /// The fill of a shape: a tint that text reads on, or the full colour when
  /// `solid` is set (`hatch` draws stripes over the tint). `surface` always
  /// fills fully.
  Paint? _fillOf(Map m) {
    final name = figStr(m['fill']);
    final color = k.mark(name);
    if (color == null) return null;
    final full = m['solid'] == true || name == 'surface';
    return Paint()..color = full ? color : k.tint(color);
  }

  /// Text colour for a label inside a shape.
  Color _inkOn(Map m) {
    final named = k.tone(m['color']);
    if (named != null) return named;
    final solid = m['solid'] == true && k.mark(m['fill']) != null;
    return solid && figStr(m['fill']) != 'surface' ? k.surface : k.ink;
  }

  void _shape(Canvas c, Map m, Path path) {
    final fill = _fillOf(m);
    if (fill != null) c.drawPath(path, fill);
    final color = m['hatch'] == true ? k.mark(m['fill']) : null;
    if (color != null) k.hatch(c, path, color);
    final stroke = _strokeOf(m);
    if (stroke != null) k.strokePath(c, path, stroke, _dashOf(m));
  }

  void _labelIn(
    Canvas c,
    Map m,
    Offset center,
    double maxWidth,
    double maxHeight,
  ) {
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.fit(
      label,
      maxWidth: math.max(12, maxWidth),
      maxHeight: maxHeight,
      size: _textSize(m['size']),
      bold: m['weight'] != 'normal',
      color: _inkOn(m),
    );
    k.paintCentered(c, tp, center);
  }

  @override
  void paint(Canvas canvas, Size size) {
    _s = size.width / _width(f);
    final elements = f['elements'];
    if (elements is! List) return;
    for (final e in elements) {
      if (e is Map) _element(canvas, e, size);
    }
  }

  void _element(Canvas c, Map m, Size size) {
    switch (figStr(m['type'])) {
      case 'rect':
        final r = Rect.fromLTWH(
          _len(m['x']),
          _len(m['y']),
          _len(m['w']),
          _len(m['h']),
        );
        final radius = _len(m['r']);
        _shape(
          c,
          m,
          Path()..addRRect(RRect.fromRectAndRadius(r, Radius.circular(radius))),
        );
        _labelIn(c, m, r.center, r.width - 8, r.height - 2);
      case 'circle':
        final at = _xy(m, 'cx', 'cy');
        final r = _len(m['r'], 10);
        _shape(c, m, Path()..addOval(Rect.fromCircle(center: at, radius: r)));
        _labelIn(c, m, at, r * 1.8, r * 1.8);
      case 'ellipse':
        final at = _xy(m, 'cx', 'cy');
        final rx = _len(m['rx'], 10), ry = _len(m['ry'], 10);
        _shape(
          c,
          m,
          Path()..addOval(
            Rect.fromCenter(center: at, width: rx * 2, height: ry * 2),
          ),
        );
        _labelIn(c, m, at, rx * 1.7, ry * 1.8);
      case 'polygon':
        final pts = _points(m['points']);
        if (pts.length < 3) return;
        _shape(c, m, Path()..addPolygon(pts, true));
        final at = figPoint(m['label_at']);
        final box = Path()..addPolygon(pts, true);
        final bounds = box.getBounds();
        _labelIn(
          c,
          m,
          at != null ? at * _s : _centroid(pts),
          m['label_width'] != null ? _len(m['label_width']) : bounds.width - 8,
          bounds.height,
        );
      case 'line':
        final a = _p(m['from']), b = _p(m['to']);
        final stroke = _strokeOf(m);
        if (stroke == null) return;
        k.strokePath(
          c,
          Path()
            ..moveTo(a.dx, a.dy)
            ..lineTo(b.dx, b.dy),
          stroke,
          _dashOf(m),
        );
      case 'polyline':
        var pts = _points(m['points']);
        if (pts.length < 2) return;
        if (m['smooth'] == true) pts = smoothThrough(pts);
        final stroke = _strokeOf(m);
        if (stroke == null) return;
        k.strokePath(c, _open(pts), stroke, _dashOf(m));
      case 'arrow':
        _arrow(c, m);
      case 'arc':
        _arc(c, m);
      case 'wedge':
        _wedge(c, m);
      case 'text':
        _text(c, m);
      case 'band':
        _band(c, m, size);
      case 'dots':
        _dotCluster(c, m);
      case 'resistor' ||
          'battery' ||
          'capacitor' ||
          'switch' ||
          'bulb' ||
          'ammeter' ||
          'voltmeter':
        _component(c, m);
      case 'force':
        _force(c, m);
      case 'male' || 'female':
        _person(c, m);
    }
  }

  List<Offset> _points(Object? raw) => [
    for (final p in raw is List ? raw : const [])
      if (figPoint(p) != null) figPoint(p)! * _s,
  ];

  static Path _open(List<Offset> pts) {
    final path = Path()..moveTo(pts.first.dx, pts.first.dy);
    for (final p in pts.skip(1)) {
      path.lineTo(p.dx, p.dy);
    }
    return path;
  }

  static Offset _centroid(List<Offset> p) {
    var a = 0.0, cx = 0.0, cy = 0.0;
    for (var i = 0; i < p.length; i++) {
      final q = p[(i + 1) % p.length];
      final cross = p[i].dx * q.dy - q.dx * p[i].dy;
      a += cross;
      cx += (p[i].dx + q.dx) * cross;
      cy += (p[i].dy + q.dy) * cross;
    }
    if (a.abs() < 1e-6) {
      return p.reduce((x, y) => x + y) / p.length.toDouble();
    }
    return Offset(cx / (3 * a), cy / (3 * a));
  }

  /// A direction for an angle in degrees, counter-clockwise from the right,
  /// on a canvas whose y runs down.
  static Offset _dir(double degrees) {
    final a = degrees * math.pi / 180;
    return Offset(math.cos(a), -math.sin(a));
  }

  // ------------------------------------------------------------------ arrows

  /// `from`, `to`, optional `via` points (an elbowed arrow) or `bend` (a
  /// curved one), `heads` (end, start, both, none) and a `label` set at
  /// `label_t` along it, moved by `label_offset`.
  void _arrow(Canvas c, Map m) {
    final a = _p(m['from']), b = _p(m['to']);
    final stroke = _strokeOf(m, width: 1.8);
    if (stroke == null) return;
    final color = stroke.color;
    final heads = figStr(m['heads']) ?? 'end';
    final atEnd = heads == 'end' || heads == 'both';
    final atStart = heads == 'start' || heads == 'both';
    const headLength = 8.0;
    final via = _points(m['via']);
    final bend = _len(m['bend']);
    final path = Path();
    late Offset startDir, endDir; // pointing out of each end
    late Offset Function(double t) along;
    if (via.isNotEmpty) {
      final pts = [a, ...via, b];
      startDir = pts[0] - pts[1];
      endDir = pts.last - pts[pts.length - 2];
      final drawn = [...pts];
      if (atStart) drawn[0] = _pull(pts[0], startDir, headLength - 1);
      if (atEnd) {
        drawn[drawn.length - 1] = _pull(pts.last, endDir, headLength - 1);
      }
      path.addPath(_open(drawn), Offset.zero);
      final lengths = [
        for (var i = 1; i < pts.length; i++) (pts[i] - pts[i - 1]).distance,
      ];
      final total = lengths.fold<double>(0, (x, y) => x + y);
      along = (t) {
        var d = t * total;
        for (var i = 0; i < lengths.length; i++) {
          if (d <= lengths[i] || i == lengths.length - 1) {
            return Offset.lerp(
              pts[i],
              pts[i + 1],
              lengths[i] == 0 ? 0 : d / lengths[i],
            )!;
          }
          d -= lengths[i];
        }
        return pts.last;
      };
    } else if (bend != 0 && (b - a).distance > 0) {
      final mid = (a + b) / 2;
      final u = (b - a) / (b - a).distance;
      // positive bend bows the arrow to the left of its direction of travel
      final control = mid + Offset(u.dy, -u.dx) * (bend * 2);
      startDir = a - control;
      endDir = b - control;
      final a2 = atStart ? _pull(a, startDir, headLength - 1) : a;
      final b2 = atEnd ? _pull(b, endDir, headLength - 1) : b;
      path
        ..moveTo(a2.dx, a2.dy)
        ..quadraticBezierTo(control.dx, control.dy, b2.dx, b2.dy);
      along = (t) {
        final q = 1 - t;
        return a * (q * q) + control * (2 * q * t) + b * (t * t);
      };
    } else {
      startDir = a - b;
      endDir = b - a;
      final a2 = atStart ? _pull(a, startDir, headLength - 1) : a;
      final b2 = atEnd ? _pull(b, endDir, headLength - 1) : b;
      path
        ..moveTo(a2.dx, a2.dy)
        ..lineTo(b2.dx, b2.dy);
      along = (t) => Offset.lerp(a, b, t)!;
    }
    k.strokePath(c, path, stroke, _dashOf(m));
    if (atEnd) k.arrowHead(c, b, endDir, color, length: headLength);
    if (atStart) k.arrowHead(c, a, startDir, color, length: headLength);
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.text(
      label,
      size: _textSize(m['size'] ?? 's'),
      bold: m['weight'] == 'bold',
      color: k.tone(m['color']) ?? k.ink,
      maxWidth: m['label_width'] != null ? _len(m['label_width']) : null,
    );
    final at =
        along(figNum(m['label_t'], 0.5)) + _p(m['label_offset'], Offset.zero);
    k.paintCentered(c, tp, at, halo: true);
  }

  static Offset _pull(Offset tip, Offset direction, double by) {
    final d = direction.distance;
    return d == 0 ? tip : tip - direction / d * by;
  }

  /// A thick arrow for a force: from `from` to `to`, or along `angle` for
  /// `length`, named beyond its head.
  void _force(Canvas c, Map m) {
    final a = _p(m['from']);
    final b = m['to'] != null
        ? _p(m['to'])
        : a + _dir(figNum(m['angle'])) * _len(m['length'], 40);
    final d = (b - a).distance;
    if (d == 0) return;
    final u = (b - a) / d;
    final color = k.mark(figStr(m['stroke']) ?? 'accent') ?? k.accent;
    final dashed = _dashOf(m);
    k.strokePath(
      c,
      Path()
        ..moveTo(a.dx, a.dy)
        ..lineTo(b.dx - u.dx * 8, b.dy - u.dy * 8),
      k.stroke(color, 2.8)..strokeCap = StrokeCap.butt,
      dashed,
    );
    k.arrowHead(c, b, u, color, length: 10.5, half: 5);
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.text(label, size: _textSize(m['size']));
    // far enough past the head that the text clears it in any direction
    final reach = 5 + (u.dx.abs() * tp.width + u.dy.abs() * tp.height) / 2;
    k.paintCentered(
      c,
      tp,
      b + u * reach + _p(m['label_offset'], Offset.zero),
      halo: true,
    );
  }

  // ----------------------------------------------------------- arcs, wedges

  void _arc(Canvas c, Map m) {
    final at = _xy(m, 'cx', 'cy');
    final r = _len(m['r'], 20);
    final start = figNum(m['start']), sweep = figNum(m['sweep'], 90);
    final stroke = _strokeOf(m, width: 1.6);
    if (stroke == null) return;
    final rect = Rect.fromCircle(center: at, radius: r);
    final path = Path()
      ..addArc(rect, -start * math.pi / 180, -sweep * math.pi / 180);
    k.strokePath(c, path, stroke, _dashOf(m));
    final heads = figStr(m['heads']);
    if (heads == 'end' || heads == 'both') {
      final tip = at + _dir(start + sweep) * r;
      final turn = sweep >= 0 ? 90.0 : -90.0;
      k.arrowHead(c, tip, _dir(start + sweep + turn), stroke.color, length: 7);
    }
    if (heads == 'start' || heads == 'both') {
      final tip = at + _dir(start) * r;
      final turn = sweep >= 0 ? -90.0 : 90.0;
      k.arrowHead(c, tip, _dir(start + turn), stroke.color, length: 7);
    }
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.text(label, size: _textSize(m['size'] ?? 's'));
    final out = _dir(start + sweep / 2);
    final reach =
        r + 4 + (out.dx.abs() * tp.width + out.dy.abs() * tp.height) / 2;
    k.paintCentered(c, tp, at + out * reach);
  }

  /// A sector of a circle, or of a ring when `r_inner` is set.
  void _wedge(Canvas c, Map m) {
    final at = _xy(m, 'cx', 'cy');
    final r = _len(m['r'], 40), inner = _len(m['r_inner']);
    final start = figNum(m['start']), sweep = figNum(m['sweep'], 90);
    final a0 = -start * math.pi / 180, da = -sweep * math.pi / 180;
    final outer = Rect.fromCircle(center: at, radius: r);
    final path = Path();
    if (sweep.abs() >= 360) {
      path.addOval(outer);
      if (inner > 0) {
        path
          ..addOval(Rect.fromCircle(center: at, radius: inner))
          ..fillType = PathFillType.evenOdd;
      }
    } else if (inner > 0) {
      final hole = Rect.fromCircle(center: at, radius: inner);
      path
        ..arcTo(outer, a0, da, true)
        ..arcTo(hole, a0 + da, -da, false)
        ..close();
    } else {
      path
        ..moveTo(at.dx, at.dy)
        ..arcTo(outer, a0, da, false)
        ..close();
    }
    _shape(c, m, path);
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final reach = m['label_r'] != null
        ? _len(m['label_r'])
        : (inner > 0 ? (inner + r) / 2 : r * 0.62);
    final center = sweep.abs() >= 360 && inner == 0
        ? at
        : at + _dir(start + sweep / 2) * reach;
    final tp = k.fit(
      label,
      maxWidth: m['label_width'] != null ? _len(m['label_width']) : r,
      size: _textSize(m['size']),
      bold: m['weight'] != 'normal',
      color: _inkOn(m),
    );
    k.paintCentered(c, tp, center);
  }

  // ------------------------------------------------------------ text, bands

  void _text(Canvas c, Map m) {
    final text = figStr(m['text']) ?? '';
    if (text.isEmpty) return;
    final anchor = figStr(m['anchor']) ?? 'middle';
    final tp = k.text(
      text,
      size: _textSize(m['size']),
      bold: m['weight'] != 'normal',
      color: k.tone(m['color']) ?? k.ink,
      maxWidth: m['max_width'] != null ? _len(m['max_width']) : null,
      align: anchor == 'start'
          ? TextAlign.left
          : (anchor == 'end' ? TextAlign.right : TextAlign.center),
    );
    final at = _xy(m, 'x', 'y');
    final left = anchor == 'start'
        ? at.dx
        : (anchor == 'end' ? at.dx - tp.width : at.dx - tp.width / 2);
    final rect = Offset(left, at.dy - tp.height / 2) & tp.size;
    if (m['halo'] == true) k.paintHalo(c, rect);
    tp.paint(c, rect.topLeft);
  }

  /// A level layer across the figure: `y`, `h`, a `label` in the middle and
  /// an optional `note` at the right.
  void _band(Canvas c, Map m, Size size) {
    final x = _len(m['x']);
    final w = m['w'] != null ? _len(m['w']) : size.width - x;
    final r = Rect.fromLTWH(x, _len(m['y']), w, _len(m['h'], 30));
    _shape(c, {'stroke': 'ink', 'line_width': 1.3, ...m}, Path()..addRect(r));
    final note = figStr(m['note']) ?? '';
    var room = r.width - 12;
    if (note.isNotEmpty) {
      final tp = k.fit(
        note,
        maxWidth: r.width * 0.45,
        maxHeight: r.height - 2,
        size: 10.5,
        bold: false,
        color: _inkOn(m),
      );
      tp.paint(c, Offset(r.right - 6 - tp.width, r.center.dy - tp.height / 2));
      room -= tp.width + 8;
    }
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.fit(
      label,
      maxWidth: room,
      maxHeight: r.height - 2,
      size: _textSize(m['size']),
      color: _inkOn(m),
    );
    final left = note.isNotEmpty || m['label_align'] == 'left'
        ? r.left + 6
        : r.center.dx - tp.width / 2;
    tp.paint(c, Offset(left, r.center.dy - tp.height / 2));
  }

  /// Particles: a dot at each of `points`, `r` units across, filled or
  /// `hollow`, round or `shape: square`.
  void _dotCluster(Canvas c, Map m) {
    final r = math.max(1.2, _len(m['r'], 3));
    final color = k.mark(figStr(m['fill']) ?? 'accent') ?? k.accent;
    final hollow = m['hollow'] == true;
    final square = m['shape'] == 'square';
    final fill = Paint()..color = hollow ? k.surface : color;
    final ring = k.stroke(hollow ? color : k.surface, hollow ? 1.6 : 0.8);
    for (final p in _points(m['points'])) {
      final rect = Rect.fromCircle(center: p, radius: square ? r * 0.9 : r);
      if (square) {
        c.drawRect(rect, fill);
        c.drawRect(rect, ring);
      } else {
        c.drawOval(rect, fill);
        c.drawOval(rect, ring);
      }
    }
  }

  // ------------------------------------------------------- circuit symbols

  /// A circuit part drawn half-way between `from` and `to`, with wire to
  /// both. Its `label` sits beside it, on the left of the direction of travel
  /// (above, for a part drawn left to right) unless `label_side` is -1.
  void _component(Canvas c, Map m) {
    final a = _p(m['from']), b = _p(m['to']);
    final d = (b - a).distance;
    if (d == 0) return;
    final u = (b - a) / d;
    final n = Offset(u.dy, -u.dx);
    final mid = (a + b) / 2;
    final wire = _strokeOf(m, width: 1.8) ?? k.stroke(k.ink, 1.8);
    final ink = wire.color;
    final type = figStr(m['type']);
    final side = figNum(m['label_side'], 1) < 0 ? -1.0 : 1.0;
    var half = 10.0; // how far the symbol reaches along the wire
    var tall = 8.0; // and across it
    void leads() {
      c.drawLine(a, mid - u * half, wire);
      c.drawLine(mid + u * half, b, wire);
    }

    switch (type) {
      case 'resistor':
        half = math.min(15, d / 2);
        tall = 5.5;
        leads();
        final path = Path()..moveTo(mid.dx - u.dx * half, mid.dy - u.dy * half);
        for (var i = 1; i < 12; i += 2) {
          final along = -half + 2 * half * i / 12;
          final up = (i ~/ 2).isEven ? tall : -tall;
          final p = mid + u * along + n * up;
          path.lineTo(p.dx, p.dy);
        }
        path.lineTo(mid.dx + u.dx * half, mid.dy + u.dy * half);
        c.drawPath(path, wire);
      case 'battery':
        half = 3.5;
        tall = 10;
        leads();
        // the long thin plate is the positive terminal, on the `to` side
        final plus = mid + u * half, minus = mid - u * half;
        c.drawLine(plus - n * 10, plus + n * 10, k.stroke(ink, 1.8));
        c.drawLine(
          minus - n * 5.5,
          minus + n * 5.5,
          k.stroke(ink, 3.6)..strokeCap = StrokeCap.butt,
        );
        final sign = k.muted;
        k.paintCentered(
          c,
          k.text('+', size: 11, color: sign),
          plus + u * 7 - n * (side * 9),
        );
        k.paintCentered(
          c,
          k.text('−', size: 11, color: sign),
          minus - u * 7 - n * (side * 9),
        );
      case 'capacitor':
        half = 3.5;
        tall = 9;
        leads();
        for (final at in [mid - u * half, mid + u * half]) {
          c.drawLine(at - n * 9, at + n * 9, k.stroke(ink, 2.2));
        }
      case 'switch':
        half = math.min(11, d / 2);
        tall = m['closed'] == true ? 4 : 11;
        leads();
        final left = mid - u * half, right = mid + u * half;
        final lever = m['closed'] == true
            ? right
            : left + (u * 0.87 + n * 0.5) * (half * 2);
        c.drawLine(left, lever, k.stroke(ink, 2));
        for (final at in [left, right]) {
          c.drawCircle(at, 2.4, Paint()..color = ink);
        }
        if (side < 0) tall = 4;
      case 'bulb':
        half = 9.5;
        tall = 9.5;
        leads();
        c.drawCircle(mid, half, Paint()..color = k.surface);
        c.drawCircle(mid, half, wire);
        final x = (u + n) * (half * 0.707), y = (u - n) * (half * 0.707);
        c.drawLine(mid - x, mid + x, k.stroke(ink, 1.5));
        c.drawLine(mid - y, mid + y, k.stroke(ink, 1.5));
      default: // ammeter, voltmeter
        half = 10.5;
        tall = 10.5;
        leads();
        c.drawCircle(mid, half, Paint()..color = k.surface);
        c.drawCircle(mid, half, wire);
        k.paintCentered(
          c,
          k.text(type == 'ammeter' ? 'A' : 'V', size: 12.5),
          mid,
        );
    }
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.text(label, size: _textSize(m['size'] ?? 's'));
    final across = n.dx.abs() * tp.width + n.dy.abs() * tp.height;
    k.paintCentered(c, tp, mid + n * (side * (tall + 4 + across / 2)));
  }

  // --------------------------------------------------------------- pedigree

  /// A pedigree symbol centred on (`x`, `y`): a square for `male`, a circle
  /// for `female`; `filled` for an affected person, `half` for a carrier.
  void _person(Canvas c, Map m) {
    final at = _xy(m, 'x', 'y');
    final half = _len(m['size'], 18) / 2;
    final rect = Rect.fromCircle(center: at, radius: half);
    final path = Path();
    if (figStr(m['type']) == 'male') {
      path.addRect(rect);
    } else {
      path.addOval(rect);
    }
    c.drawPath(path, Paint()..color = m['filled'] == true ? k.ink : k.surface);
    if (m['half'] == true && m['filled'] != true) {
      c.save();
      c.clipPath(path);
      c.drawRect(
        Rect.fromLTRB(rect.left, rect.top, at.dx, rect.bottom),
        Paint()..color = k.ink,
      );
      c.restore();
    }
    c.drawPath(path, k.stroke(k.ink, 1.8));
    final label = figStr(m['label']) ?? '';
    if (label.isEmpty) return;
    final tp = k.text(label, size: 10.5, bold: false);
    k.paintCentered(c, tp, at + Offset(0, half + 3 + tp.height / 2));
  }

  @override
  bool shouldRepaint(covariant DiagramPainter old) =>
      old.f != f || old.k.ink != k.ink || old.k.surface != k.surface;
}
