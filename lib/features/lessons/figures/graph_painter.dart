import 'dart:math' as math;

import 'package:flutter/material.dart';

import 'figure_ink.dart';

/// Draws a `graph` figure: numbered axes carrying lines and curves, points,
/// shaded regions, a histogram, a bar chart, a dot plot or box plots.
///
/// The first form of this figure drew straight labelled lines only, and
/// released content depends on it, so every key it understood then still
/// means the same thing: `x_label`, `y_label`, `x_min`, `y_min`, `x_max`,
/// `y_max`, `x_ticks`, `y_ticks`, `lines` (`label`, `points`, `dashed`,
/// `label_at`), `points` (`x`, `y`, `label`), `guides`, `hlines`, `vlines`.
/// `docs/content.md` lists what has been added.
class GraphPainter extends CustomPainter {
  GraphPainter(this.f, this.k);

  final Map<String, dynamic> f;
  final FigureInk k;

  static const double _legendRow = 18;

  static List _list(Object? v) => v is List ? v : const [];

  /// The entries of a list that are objects; anything else is skipped.
  static List<Map> _maps(Object? v) => [
    for (final x in _list(v))
      if (x is Map) x,
  ];

  static String _mode(Map f) {
    if (_maps(f['boxes']).isNotEmpty) return 'boxes';
    if (f['dots'] is Map) return 'dots';
    if (f['bars'] is Map) return 'bars';
    return 'xy';
  }

  /// The size the figure needs when [available] logical pixels are free.
  static Size sizeFor(Map<String, dynamic> f, double available, FigureInk k) {
    final width = math.min(300.0, available);
    switch (_mode(f)) {
      case 'boxes':
        return Size(width, 10 + _maps(f['boxes']).length * 46.0 + 40);
      case 'dots':
        final most = _dotCounts(f).fold<double>(1, (a, e) => math.max(a, e.dy));
        return Size(width, 12 + (most * 14).clamp(42, 170).toDouble() + 40);
    }
    var height = 236.0;
    if (_mode(f) == 'bars') height += _categoryExtra(f, width, k);
    final legend = _legendItems(f);
    if (legend.isNotEmpty) {
      height += 4 + _legendRows(legend, width, k) * _legendRow;
    }
    return Size(width, height);
  }

  // ---------------------------------------------------------------- legend

  static List<_LegendItem> _legendItems(Map f) {
    final items = <_LegendItem>[];
    if (_mode(f) == 'bars') {
      final series = _maps((f['bars'] as Map)['series']);
      if (series.length > 1) {
        for (var i = 0; i < series.length; i++) {
          final name = figStr(series[i]['label']) ?? '';
          if (name.isNotEmpty) items.add(_LegendItem(name, i, bar: true));
        }
      }
      return items;
    }
    if (f['legend'] != true) return items;
    final lines = _maps(f['lines']);
    for (var i = 0; i < lines.length; i++) {
      final name = figStr(lines[i]['label']) ?? '';
      if (name.isNotEmpty) items.add(_LegendItem(name, i));
    }
    return items;
  }

  static const double _swatchLine = 26, _swatchBar = 12;

  static double _legendWidth(_LegendItem item, FigureInk k) =>
      (item.bar ? _swatchBar : _swatchLine) +
      5 +
      k.text(item.label, size: 11.5, bold: false).width +
      12;

  static int _legendRows(List<_LegendItem> items, double width, FigureInk k) {
    var rows = 1;
    var x = 0.0;
    for (final item in items) {
      final w = _legendWidth(item, k);
      if (x > 0 && x + w - 12 > width) {
        rows++;
        x = 0;
      }
      x += w;
    }
    return rows;
  }

  // ------------------------------------------------------------- bar helpers

  static const double _padL = 44, _padB = 40, _padT = 14;

  static double _padR(Map f) {
    if (_mode(f) == 'bars') return 14;
    if (_list(f['hlines']).isNotEmpty) return 36;
    final lines = _list(f['lines']);
    if (lines.isEmpty || f['legend'] == true) return 16;
    return 36;
  }

  /// Extra height for category names that need a second line.
  static double _categoryExtra(Map f, double width, FigureInk k) {
    final cats = _list((f['bars'] as Map)['categories']);
    if (cats.isEmpty) return 0;
    final band = (width - _padL - _padR(f)) / cats.length;
    var lines = 1;
    for (final cat in cats) {
      final tp = k.text(
        cat.toString(),
        size: 10.5,
        bold: false,
        maxWidth: band - 2,
        maxLines: 2,
      );
      lines = math.max(lines, tp.computeLineMetrics().length);
    }
    return (lines - 1) * 12.0;
  }

  static List<Offset> _dotCounts(Map f) => [
    for (final v in _list((f['dots'] as Map?)?['values']))
      if (figPoint(v) != null) figPoint(v)!,
  ];

  // ------------------------------------------------------------------ ticks

  static String _tick(Object? v) {
    if (v is num) {
      return v == v.roundToDouble()
          ? v.round().toString().replaceFirst('-', '−')
          : v.toString().replaceFirst('-', '−');
    }
    return v?.toString() ?? '';
  }

  /// A tick is a number, or `{"value": 1.5708, "label": "π/2"}`.
  static List<_Tick> _ticks(Object? raw) => [
    for (final t in _list(raw))
      if (t is Map)
        _Tick(figNum(t['value']), figStr(t['label']) ?? _tick(t['value']))
      else
        _Tick(figNum(t), _tick(t)),
  ];

  // ------------------------------------------------------------------- paint

  late double _xMin, _xMax, _yMin, _yMax;
  late Rect _plot;
  final _labels = _Placer();

  Offset _px(double x, double y) => Offset(
    _plot.left + (x - _xMin) / (_xMax - _xMin) * _plot.width,
    _plot.bottom - (y - _yMin) / (_yMax - _yMin) * _plot.height,
  );

  void _small(
    Canvas c,
    String text,
    Offset at, {
    int anchor = 0,
    Color? color,
    bool bold = false,
  }) {
    if (text.isEmpty) return;
    final tp = k.text(text, size: bold ? 12.5 : 10.5, bold: bold, color: color);
    final dx = anchor < 0 ? 0.0 : (anchor > 0 ? tp.width : tp.width / 2);
    final topLeft = at - Offset(dx, tp.height / 2);
    tp.paint(c, topLeft);
    _labels.taken.add(topLeft & tp.size);
  }

  void _axisTitles(Canvas c, Size s, double baseHeight) {
    final xLabel = figStr(f['x_label']);
    if (xLabel != null && xLabel.isNotEmpty) {
      final tp = k.fit(xLabel, maxWidth: s.width, size: 13);
      k.paintCentered(c, tp, Offset(_plot.center.dx, baseHeight - 9));
    }
    final yLabel = figStr(f['y_label']);
    if (yLabel != null && yLabel.isNotEmpty) {
      c.save();
      c.translate(10, _plot.center.dy);
      c.rotate(-math.pi / 2);
      final tp = k.fit(yLabel, maxWidth: _plot.height + 30, size: 13);
      k.paintCentered(c, tp, Offset.zero);
      c.restore();
    }
  }

  @override
  void paint(Canvas canvas, Size size) {
    _labels.taken.clear();
    _labels.marks.clear();
    _labels.bounds = Rect.fromLTRB(-10, 0, size.width + 10, size.height);
    _xMin = figNum(f['x_min']);
    _yMin = figNum(f['y_min']);
    _xMax = figNum(f['x_max'], 10);
    _yMax = figNum(f['y_max'], 10);
    if (_xMax <= _xMin) _xMax = _xMin + 1;
    if (_yMax <= _yMin) _yMax = _yMin + 1;
    switch (_mode(f)) {
      case 'boxes':
        _boxes(canvas, size);
      case 'dots':
        _dots(canvas, size);
      case 'bars':
        _bars(canvas, size);
      default:
        _xy(canvas, size);
    }
  }

  Paint get _faint => Paint()
    ..color = k.ink.withValues(alpha: 0.13)
    ..strokeWidth = 1;
  Paint get _axis => Paint()
    ..color = k.ink
    ..style = PaintingStyle.stroke
    ..strokeWidth = 2;

  // --------------------------------------------------------------- xy graph

  void _xy(Canvas c, Size s) {
    final legend = _legendItems(f);
    final legendHeight = legend.isEmpty
        ? 0.0
        : 4 + _legendRows(legend, s.width, k) * _legendRow;
    final baseHeight = s.height - legendHeight;
    _plot = Rect.fromLTRB(_padL, _padT, s.width - _padR(f), baseHeight - _padB);
    final grid = f['grid'] != false;
    final dash = Paint()
      ..color = k.ink.withValues(alpha: 0.7)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.2;

    final lines = <_Line>[];
    var index = 0;
    for (final raw in _maps(f['lines'])) {
      lines.add(_Line(raw, index++, this));
    }

    _regions(c, lines);

    for (final t in _ticks(f['x_ticks'])) {
      final p = _px(t.value, _yMin);
      if (grid) c.drawLine(Offset(p.dx, _plot.top), p, _faint);
      _small(c, t.label, Offset(p.dx, _plot.bottom + 10));
    }
    for (final t in _ticks(f['y_ticks'])) {
      final p = _px(_xMin, t.value);
      if (grid) c.drawLine(p, Offset(_plot.right, p.dy), _faint);
      _small(c, t.label, Offset(_plot.left - 6, p.dy), anchor: 1);
    }

    _histogram(c);

    // The axes cross at zero when zero is inside the range; otherwise they
    // run along the bottom and the left of the plot.
    final axisY = _yMin < 0 && _yMax > 0 ? _px(_xMin, 0).dy : _plot.bottom;
    final axisX = _xMin < 0 && _xMax > 0 ? _px(0, _yMin).dx : _plot.left;
    c.drawLine(Offset(_plot.left, axisY), Offset(_plot.right, axisY), _axis);
    c.drawLine(Offset(axisX, _plot.top), Offset(axisX, _plot.bottom), _axis);

    for (final m in _maps(f['hlines'])) {
      final a = _px(_xMin, figNum(m['y']));
      k.strokePath(
        c,
        Path()
          ..moveTo(a.dx, a.dy)
          ..lineTo(_plot.right, a.dy),
        dash,
        FigureInk.dashes['dashed'],
      );
      _small(
        c,
        figStr(m['label']) ?? '',
        Offset(_plot.right + 4, a.dy),
        anchor: -1,
        bold: true,
      );
    }
    for (final m in _maps(f['vlines'])) {
      final a = _px(figNum(m['x']), _yMin);
      k.strokePath(
        c,
        Path()
          ..moveTo(a.dx, a.dy)
          ..lineTo(a.dx, _plot.top),
        dash,
        FigureInk.dashes['dashed'],
      );
      _small(
        c,
        figStr(m['label']) ?? '',
        Offset(a.dx, _plot.top - 7),
        bold: true,
      );
    }
    for (final m in _maps(f['guides'])) {
      final p = _px(figNum(m['x']), figNum(m['y']));
      final floor = Offset(p.dx, axisY);
      final wall = Offset(axisX, p.dy);
      for (final from in [wall, floor]) {
        k.strokePath(
          c,
          Path()
            ..moveTo(from.dx, from.dy)
            ..lineTo(p.dx, p.dy),
          dash,
          FigureInk.dashes['dashed'],
        );
      }
    }

    // Lines are cut off at the edge of the plot, so a curve that leaves the
    // range does not run over the tick numbers.
    c.save();
    c.clipRect(_plot.inflate(2.5));
    for (final line in lines) {
      line.draw(c);
    }
    c.restore();
    for (final line in lines) {
      line.decorate(c);
      for (final seg in line.dense) {
        _labels.addPath(seg);
      }
    }

    final marks = <(Map, Offset)>[
      for (final p in _maps(f['points']))
        (p, _px(figNum(p['x']), figNum(p['y']))),
    ];
    for (final (m, at) in marks) {
      final color = k.mark(m['color']) ?? k.ink;
      if (m['open'] == true) {
        c.drawCircle(at, 4, Paint()..color = k.surface);
        c.drawCircle(at, 4, k.stroke(color, 1.8));
      } else {
        c.drawCircle(at, 4, Paint()..color = color);
      }
      _labels.marks.add(at);
    }

    _regionLabels(c);

    for (final (m, at) in marks) {
      final label = figStr(m['label']) ?? '';
      if (label.isEmpty) continue;
      final tp = k.text(label, size: 12.5);
      const compass = {
        'ne': _Cand(Offset(7, -9), -1),
        'nw': _Cand(Offset(-7, -9), 1),
        'se': _Cand(Offset(7, 9), -1),
        'sw': _Cand(Offset(-7, 9), 1),
        'n': _Cand(Offset(0, -13), 0),
        's': _Cand(Offset(0, 13), 0),
        'e': _Cand(Offset(8, 0), -1),
        'w': _Cand(Offset(-8, 0), 1),
      };
      final forced = compass[figStr(m['label_pos'])];
      final rect = _labels.place(tp.size, at, [
        if (forced != null) forced else ...compass.values,
      ]);
      tp.paint(c, rect.topLeft);
    }

    final direct = f['legend'] != true;
    for (final line in lines) {
      line.label(c, direct: direct);
    }

    for (final m in _maps(f['notes'])) {
      final text = figStr(m['text']) ?? '';
      if (text.isEmpty) continue;
      final tp = k.text(text, size: 11.5, bold: m['bold'] == true);
      k.paintCentered(c, tp, _px(figNum(m['x']), figNum(m['y'])), halo: true);
    }

    _axisTitles(c, s, baseHeight);
    _legend(c, s, legend, baseHeight, lines);
  }

  void _histogram(Canvas c) {
    final h = f['histogram'];
    if (h is! Map) return;
    final edges = [for (final e in _list(h['edges'])) figNum(e)];
    final counts = [for (final n in _list(h['counts'])) figNum(n)];
    final base = _px(_xMin, math.max(_yMin, 0)).dy;
    final fill = Paint()..color = k.accent.withValues(alpha: 0.82);
    for (var i = 0; i < counts.length && i + 1 < edges.length; i++) {
      final a = _px(edges[i], counts[i]), b = _px(edges[i + 1], counts[i]);
      if ((base - a.dy).abs() < 0.5) continue;
      c.drawRect(Rect.fromLTRB(a.dx + 0.75, a.dy, b.dx - 0.75, base), fill);
    }
  }

  // ---------------------------------------------------------------- regions

  final _regionTags = <(String, Offset)>[];

  /// Shaded areas: `under` one line down to `base`, `between` two lines, or a
  /// `polygon`, each from `from` to `to` on the horizontal axis.
  void _regions(Canvas c, List<_Line> lines) {
    _regionTags.clear();
    _Line? find(Object? ref) {
      if (ref is num) {
        return ref >= 0 && ref < lines.length ? lines[ref.toInt()] : null;
      }
      for (final l in lines) {
        if (l.name == ref?.toString()) return l;
      }
      return null;
    }

    var n = 0;
    c.save();
    c.clipRect(_plot);
    for (final m in _maps(f['regions'])) {
      final from = figNum(m['from'], _xMin), to = figNum(m['to'], _xMax);
      var shape = <Offset>[];
      switch (figStr(m['kind'])) {
        case 'under':
          final top = find(m['line'])?.between(from, to) ?? const [];
          if (top.length >= 2) {
            final base = _px(_xMin, figNum(m['base'], math.max(_yMin, 0))).dy;
            shape = [
              ...top,
              Offset(top.last.dx, base),
              Offset(top.first.dx, base),
            ];
          }
        case 'between':
          final pair = _list(m['lines']);
          if (pair.length == 2) {
            final a = find(pair[0])?.between(from, to) ?? const [];
            final b = find(pair[1])?.between(from, to) ?? const [];
            if (a.length >= 2 && b.length >= 2) shape = [...a, ...b.reversed];
          }
        default:
          shape = [
            for (final p in _list(m['points']))
              if (figPoint(p) != null) _px(figPoint(p)!.dx, figPoint(p)!.dy),
          ];
      }
      if (shape.length < 3) continue;
      const order = [0, 2, 3, 4];
      final color = k.mark(m['color']) ?? k.marks[order[n % order.length]];
      n++;
      final path = Path()..addPolygon(shape, true);
      c.drawPath(path, Paint()..color = color.withValues(alpha: 0.24));
      if (m['hatch'] == true) {
        c.save();
        c.clipPath(path);
        final b = path.getBounds();
        final stripe = Paint()
          ..color = color.withValues(alpha: 0.75)
          ..strokeWidth = 1.1;
        for (var x = b.left - b.height; x < b.right; x += 6.0) {
          c.drawLine(Offset(x, b.bottom), Offset(x + b.height, b.top), stripe);
        }
        c.restore();
      }
      final label = figStr(m['label']) ?? '';
      if (label.isNotEmpty) {
        final at = figPoint(m['label_at']);
        _regionTags.add((
          label,
          at != null ? _px(at.dx, at.dy) : _centroid(shape),
        ));
      }
    }
    c.restore();
  }

  void _regionLabels(Canvas c) {
    for (final (label, at) in _regionTags) {
      final tp = k.text(label, size: 11.5);
      _labels.taken.add(k.paintCentered(c, tp, at, halo: true));
    }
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

  // ----------------------------------------------------------------- legend

  void _legend(
    Canvas c,
    Size s,
    List<_LegendItem> items,
    double top,
    List<_Line> lines,
  ) {
    if (items.isEmpty) return;
    final widths = [for (final item in items) _legendWidth(item, k)];
    // rows, each centred
    final rows = <List<int>>[[]];
    var x = 0.0;
    for (var i = 0; i < items.length; i++) {
      if (x > 0 && x + widths[i] - 12 > s.width) {
        rows.add([]);
        x = 0;
      }
      rows.last.add(i);
      x += widths[i];
    }
    var y = top + 4 + _legendRow / 2;
    for (final row in rows) {
      final total = row.fold<double>(0, (a, i) => a + widths[i]) - 12;
      var left = (s.width - total) / 2;
      for (final i in row) {
        final item = items[i];
        if (item.bar) {
          final r = Rect.fromCenter(
            center: Offset(left + _swatchBar / 2, y),
            width: _swatchBar,
            height: _swatchBar,
          );
          k.fillPattern(
            c,
            Path()..addRect(r),
            k.marks[_barSlot(item.index)],
            item.index,
          );
        } else {
          final line = lines[item.index];
          final a = Offset(left, y), b = Offset(left + _swatchLine, y);
          k.strokePath(
            c,
            Path()
              ..moveTo(a.dx, a.dy)
              ..lineTo(b.dx, b.dy),
            line.paint,
            line.pattern,
          );
          if (line.marker != null) {
            line.drawMarker(c, Offset(left + _swatchLine / 2, y));
          }
        }
        final tp = k.text(item.label, size: 11.5, bold: false);
        tp.paint(
          c,
          Offset(
            left + (item.bar ? _swatchBar : _swatchLine) + 5,
            y - tp.height / 2,
          ),
        );
        left += widths[i];
      }
      y += _legendRow;
    }
  }

  /// Bars skip the ink slot: a black bar beside coloured ones reads as a
  /// total, not as one more series.
  static int _barSlot(int i) => const [0, 2, 3, 4][i % 4];

  // -------------------------------------------------------------- bar chart

  void _bars(Canvas c, Size s) {
    final bars = f['bars'] as Map;
    final cats = [for (final x in _list(bars['categories'])) x.toString()];
    final series = _maps(bars['series']);
    final legend = _legendItems(f);
    final extra = _categoryExtra(f, s.width, k);
    final legendHeight = legend.isEmpty
        ? 0.0
        : 4 + _legendRows(legend, s.width, k) * _legendRow;
    final baseHeight = s.height - legendHeight;
    _plot = Rect.fromLTRB(
      _padL,
      _padT,
      s.width - _padR(f),
      baseHeight - _padB - extra,
    );
    for (final t in _ticks(f['y_ticks'])) {
      final p = _px(_xMin, t.value);
      c.drawLine(Offset(_plot.left, p.dy), Offset(_plot.right, p.dy), _faint);
      _small(c, t.label, Offset(_plot.left - 6, p.dy), anchor: 1);
    }
    final zero = _px(_xMin, math.min(math.max(_yMin, 0), _yMax)).dy;
    if (cats.isNotEmpty && series.isNotEmpty) {
      final band = _plot.width / cats.length;
      final m = series.length;
      final group = band * (m == 1 ? 0.6 : 0.76);
      final w = (group - (m - 1) * 2) / m;
      for (var i = 0; i < cats.length; i++) {
        final left = _plot.left + band * i + (band - group) / 2;
        for (var j = 0; j < m; j++) {
          final values = _list(series[j]['values']);
          if (i >= values.length || values[i] == null) continue;
          final v = figNum(values[i]);
          final top = _px(_xMin, v).dy;
          final r = Rect.fromLTRB(
            left + j * (w + 2),
            math.min(top, zero),
            left + j * (w + 2) + w,
            math.max(top, zero),
          );
          final path = Path()..addRect(r);
          k.fillPattern(c, path, k.marks[_barSlot(j)], j);
          if (bars['show_values'] == true) {
            final tp = k.text(_tick(values[i]), size: 10, bold: false);
            tp.paint(
              c,
              Offset(
                r.center.dx - tp.width / 2,
                v >= 0 ? r.top - tp.height - 1 : r.bottom + 1,
              ),
            );
          }
        }
        final tp = k.text(
          cats[i],
          size: 10.5,
          bold: false,
          maxWidth: band - 2,
          maxLines: 2,
        );
        tp.paint(
          c,
          Offset(
            _plot.left + band * (i + 0.5) - tp.width / 2,
            _plot.bottom + 4.5,
          ),
        );
      }
    }
    c.drawLine(Offset(_plot.left, zero), Offset(_plot.right, zero), _axis);
    c.drawLine(_plot.topLeft, _plot.bottomLeft, _axis);
    _axisTitles(c, s, baseHeight);
    _legend(c, s, legend, baseHeight, const []);
  }

  // --------------------------------------------------------------- dot plot

  void _dots(Canvas c, Size s) {
    _plot = Rect.fromLTRB(16, 12, s.width - 16, s.height - _padB);
    final values = _dotCounts(f);
    final ticks = _ticks(f['x_ticks']);
    for (final t in ticks) {
      final p = _px(t.value, _yMin);
      c.drawLine(p, p + const Offset(0, 4), _axis..strokeWidth = 1.4);
      _small(c, t.label, Offset(p.dx, _plot.bottom + 12));
    }
    c.drawLine(_plot.bottomLeft, _plot.bottomRight, _axis);
    if (values.isNotEmpty) {
      final most = values.fold<double>(1, (a, e) => math.max(a, e.dy));
      var gap = _plot.width;
      final xs = [for (final v in values) v.dx]..sort();
      for (var i = 1; i < xs.length; i++) {
        if (xs[i] > xs[i - 1]) {
          gap = math.min(gap, _px(xs[i], 0).dx - _px(xs[i - 1], 0).dx);
        }
      }
      final d = [13.0, (_plot.height - 4) / most, gap].reduce(math.min);
      final dot = Paint()..color = k.accent;
      for (final v in values) {
        final x = _px(v.dx, 0).dx;
        for (var i = 0; i < v.dy.round(); i++) {
          c.drawCircle(
            Offset(x, _plot.bottom - 4 - d / 2 - i * d),
            math.max(1.5, d / 2 - 1),
            dot,
          );
        }
      }
    }
    _axisTitles(c, s, s.height);
  }

  // -------------------------------------------------------------- box plots

  void _boxes(Canvas c, Size s) {
    final boxes = _maps(f['boxes']);
    _plot = Rect.fromLTRB(16, 10, s.width - 16, s.height - _padB);
    for (final t in _ticks(f['x_ticks'])) {
      final p = _px(t.value, _yMin);
      c.drawLine(Offset(p.dx, _plot.top), p, _faint);
      _small(c, t.label, Offset(p.dx, _plot.bottom + 10));
    }
    c.drawLine(_plot.bottomLeft, _plot.bottomRight, _axis);
    final line = k.stroke(k.ink, 1.8);
    for (var i = 0; i < boxes.length; i++) {
      final b = boxes[i];
      final top = _plot.top + i * 46.0;
      final label = figStr(b['label']) ?? '';
      if (label.isNotEmpty) {
        k.text(label, size: 11.5).paint(c, Offset(_plot.left, top + 1));
      }
      final y = top + 31;
      double x(String key) => _px(figNum(b[key]), 0).dx;
      final box = Rect.fromLTRB(x('q1'), y - 10, x('q3'), y + 10);
      c.drawLine(Offset(x('min'), y), Offset(box.left, y), line);
      c.drawLine(Offset(box.right, y), Offset(x('max'), y), line);
      for (final end in [x('min'), x('max')]) {
        c.drawLine(Offset(end, y - 6), Offset(end, y + 6), line);
      }
      c.drawRect(box, Paint()..color = k.tint(k.accent));
      c.drawRect(box, k.stroke(k.accent, 2));
      c.drawLine(
        Offset(x('median'), box.top),
        Offset(x('median'), box.bottom),
        k.stroke(k.ink, 2.8)..strokeCap = StrokeCap.butt,
      );
      for (final o in _list(b['outliers'])) {
        final at = Offset(_px(figNum(o), 0).dx, y);
        c.drawCircle(at, 3, Paint()..color = k.surface);
        c.drawCircle(at, 3, k.stroke(k.ink, 1.5));
      }
    }
    _axisTitles(c, s, s.height);
  }

  @override
  bool shouldRepaint(covariant GraphPainter old) =>
      old.f != f || old.k.ink != k.ink || old.k.surface != k.surface;
}

class _Tick {
  _Tick(this.value, this.label);
  final double value;
  final String label;
}

class _LegendItem {
  _LegendItem(this.label, this.index, {this.bar = false});
  final String label;
  final int index;
  final bool bar;
}

/// One entry of `lines`: its pixel path, its paint and its name.
class _Line {
  _Line(this.m, this.index, this.g) {
    final k = g.k;
    final slot = FigureInk.slot(m['color']);
    final i = slot >= 0 ? slot : index % k.marks.length;
    color = k.marks[i];
    tone = k.tones[i];
    paint = k.stroke(color, 2.6);
    final style = m['dashed'] == true ? 'dashed' : figStr(m['style']);
    // With a legend instead of names at the lines' ends, each line takes its
    // own dash pattern unless the figure sets one.
    final auto = g.f['legend'] == true && style == null
        ? FigureInk.dashOrder[index % FigureInk.dashOrder.length]
        : style;
    pattern = FigureInk.dashes[auto];
    final mk = m['markers'];
    marker = mk == true
        ? const ['circle', 'square', 'triangle', 'diamond'][index % 4]
        : (mk is String ? mk : null);
    final raw = m['segments'] is List
        ? GraphPainter._list(m['segments'])
        : [m['points']];
    for (final seg in raw) {
      final pts = [
        for (final p in GraphPainter._list(seg))
          if (figPoint(p) != null) g._px(figPoint(p)!.dx, figPoint(p)!.dy),
      ];
      if (pts.length < 2) continue;
      given.add(pts);
      dense.add(m['curve'] == true ? smoothThrough(pts) : pts);
    }
  }

  final Map m;
  final int index;
  final GraphPainter g;
  late final Color color, tone;
  late final Paint paint;
  List<double>? pattern;
  String? marker;

  /// The points as given, and the points actually drawn (many more for a
  /// smoothed curve), one list for each unbroken piece.
  final given = <List<Offset>>[];
  final dense = <List<Offset>>[];

  String get name => figStr(m['label']) ?? '';

  bool get _arrowAtStart => const ['start', 'both'].contains(m['arrows']);
  bool get _arrowAtEnd => const ['end', 'both'].contains(m['arrows']);

  /// [seg] without its last [by] pixels, so that the line stops inside its
  /// arrowhead and not beyond the tip.
  static List<Offset> _shorten(List<Offset> seg, double by) {
    final out = [...seg];
    if (out.length < 2) return out;
    var left = by;
    while (out.length > 2 &&
        (out.last - out[out.length - 2]).distance <= left) {
      left -= (out.last - out[out.length - 2]).distance;
      out.removeLast();
    }
    final a = out[out.length - 2], b = out.last;
    final d = (b - a).distance;
    if (d > left) out[out.length - 1] = b - (b - a) / d * left;
    return out;
  }

  void draw(Canvas c) {
    for (var i = 0; i < dense.length; i++) {
      var seg = dense[i];
      if (_arrowAtEnd && i == dense.length - 1) seg = _shorten(seg, 5);
      if (_arrowAtStart && i == 0) {
        seg = _shorten(seg.reversed.toList(), 5).reversed.toList();
      }
      final path = Path()..moveTo(seg.first.dx, seg.first.dy);
      for (final p in seg.skip(1)) {
        path.lineTo(p.dx, p.dy);
      }
      g.k.strokePath(c, path, paint, pattern);
    }
  }

  void drawMarker(Canvas c, Offset at) {
    const r = 3.6;
    final path = Path();
    switch (marker) {
      case 'square':
        path.addRect(Rect.fromCircle(center: at, radius: r - 0.4));
      case 'triangle':
        path
          ..moveTo(at.dx, at.dy - r - 0.6)
          ..lineTo(at.dx + r + 0.4, at.dy + r - 0.6)
          ..lineTo(at.dx - r - 0.4, at.dy + r - 0.6)
          ..close();
      case 'diamond':
        path
          ..moveTo(at.dx, at.dy - r - 0.8)
          ..lineTo(at.dx + r + 0.8, at.dy)
          ..lineTo(at.dx, at.dy + r + 0.8)
          ..lineTo(at.dx - r - 0.8, at.dy)
          ..close();
      default:
        path.addOval(Rect.fromCircle(center: at, radius: r));
    }
    c.drawPath(path, Paint()..color = color);
    c.drawPath(path, g.k.stroke(g.k.surface, 1));
  }

  /// Markers at the given points and arrowheads at the ends.
  void decorate(Canvas c) {
    if (dense.isEmpty) return;
    if (marker != null) {
      for (final seg in given) {
        for (final p in seg) {
          drawMarker(c, p);
          g._labels.marks.add(p);
        }
      }
    }
    Offset back(List<Offset> seg, bool atEnd) {
      // a point a few pixels back along the line, to aim the arrowhead
      final pts = atEnd ? seg.reversed.toList() : seg;
      for (final p in pts.skip(1)) {
        if ((p - pts.first).distance >= 4) return p;
      }
      return pts.last;
    }

    if (_arrowAtEnd) {
      final seg = dense.last;
      g.k.arrowHead(c, seg.last, seg.last - back(seg, true), color);
    }
    if (_arrowAtStart) {
      final seg = dense.first;
      g.k.arrowHead(c, seg.first, seg.first - back(seg, false), color);
    }
  }

  /// The drawn points with x between two axis values, ends interpolated.
  List<Offset> between(double from, double to) {
    final a = g._px(from, 0).dx, b = g._px(to, 0).dx;
    final out = <Offset>[];
    for (final seg in dense) {
      for (var i = 0; i < seg.length; i++) {
        final p = seg[i];
        if (i > 0) {
          final q = seg[i - 1];
          for (final edge in [a, b]) {
            if ((q.dx < edge && p.dx > edge) || (q.dx > edge && p.dx < edge)) {
              final t = (edge - q.dx) / (p.dx - q.dx);
              out.add(Offset(edge, q.dy + (p.dy - q.dy) * t));
            }
          }
        }
        if (p.dx >= a - 1e-6 && p.dx <= b + 1e-6) out.add(p);
      }
    }
    return out;
  }

  void label(Canvas c, {required bool direct}) {
    if (name.isEmpty || dense.isEmpty) return;
    final at = m['label_at'];
    if (at == 'none' || (!direct && at == null)) return;
    final tp = g.k.text(name, size: 12.5, color: tone);
    final fixed = figPoint(at);
    if (fixed != null) {
      final rect = Rect.fromCenter(
        center: g._px(fixed.dx, fixed.dy),
        width: tp.width,
        height: tp.height,
      );
      g.k.paintHalo(c, rect);
      tp.paint(c, rect.topLeft);
      g._labels.taken.add(rect);
      return;
    }
    final atStart = at == 'start';
    final end = atStart ? dense.first.first : dense.last.last;
    final plot = g._plot;
    final headed = (atStart ? _arrowAtStart : _arrowAtEnd) ? 3.0 : 0.0;
    // a line that ends on the bottom axis, short of the right edge, has its
    // name lifted clear of the tick numbers
    final onFloor = end.dy >= plot.bottom - 1 && end.dx < plot.right - 1;
    final out = atStart ? -1.0 : 1.0;
    final side = atStart ? 1 : -1;
    final inCorner = !onFloor && end.dy >= plot.bottom - 1;
    final rect = g._labels.place(tp.size, end, [
      _Cand(
        Offset(
          out * ((onFloor ? 7 : 5) + headed),
          onFloor ? -10 : (inCorner ? -9 : 0),
        ),
        side,
      ),
      _Cand(Offset(out * (5 + headed), -11), side),
      _Cand(Offset(out * (5 + headed), 11), side),
      _Cand(Offset(-out * 2, -12), -side),
      _Cand(Offset(-out * 2, 12), -side),
      _Cand(Offset(out * (5 + headed), -22), side),
      _Cand(Offset(out * (5 + headed), 22), side),
      _Cand(Offset(-out * 2, -24), -side),
      _Cand(Offset(-out * 2, 24), -side),
    ]);
    tp.paint(c, rect.topLeft);
  }
}

/// A place to try for a label: [offset] from the thing it names, and which
/// edge of the text sits there (-1 its left edge, 0 its centre, 1 its right).
class _Cand {
  const _Cand(this.offset, this.anchor);
  final Offset offset;
  final int anchor;
}

/// Keeps labels off each other, off the lines and inside the figure: each
/// label takes the first of its candidate places that is free, or failing
/// that the one with the least under it.
class _Placer {
  final taken = <Rect>[];
  final marks = <Offset>[];
  Rect bounds = Rect.zero;

  /// Records a drawn line as something labels should keep off.
  void addPath(List<Offset> pts) {
    for (var i = 1; i < pts.length; i++) {
      final a = pts[i - 1], b = pts[i];
      final n = math.max(1, ((b - a).distance / 3).ceil());
      for (var j = 0; j <= n; j++) {
        marks.add(Offset.lerp(a, b, j / n)!);
      }
    }
  }

  Rect place(Size size, Offset at, List<_Cand> candidates) {
    Rect? best;
    var bestScore = double.infinity;
    for (var i = 0; i < candidates.length; i++) {
      final cand = candidates[i];
      final p = at + cand.offset;
      final left = cand.anchor < 0
          ? p.dx
          : (cand.anchor > 0 ? p.dx - size.width : p.dx - size.width / 2);
      final rect = Rect.fromLTWH(
        left,
        p.dy - size.height / 2,
        size.width,
        size.height,
      );
      var score = i * 0.5;
      if (rect.left < bounds.left ||
          rect.right > bounds.right ||
          rect.top < bounds.top ||
          rect.bottom > bounds.bottom) {
        score += 1000;
      }
      for (final r in taken) {
        if (r.overlaps(rect.inflate(1))) score += 200;
      }
      final near = rect.deflate(1.5);
      for (final m in marks) {
        if (near.contains(m)) score += 4;
      }
      if (score < bestScore) {
        bestScore = score;
        best = rect;
      }
    }
    best ??= Rect.fromCenter(
      center: at,
      width: size.width,
      height: size.height,
    );
    taken.add(best);
    return best;
  }
}
