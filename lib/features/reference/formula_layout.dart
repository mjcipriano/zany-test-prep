import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../domain/models/formula.dart';

/// The text style of a formula. The code face stands in for the signs Roboto
/// lacks (∪, ∩, ←, ∥); it is bundled, so they never show as empty boxes.
TextStyle formulaStyle(TextStyle base) => base.copyWith(
  fontFamily: base.fontFamily ?? AppTheme.bodyFont,
  fontFamilyFallback: const [AppTheme.codeFont],
);

/// A piece of a formula with its size: [up] and [down] are measured from the
/// baseline. It paints itself with its left end of the baseline at a point.
abstract class _Box {
  double get width;
  double get up;
  double get down;
  void paint(Canvas canvas, Offset at);
  void dispose() {}
}

class _Glyphs extends _Box {
  _Glyphs(String text, double size, TextStyle style)
    : _painter = TextPainter(
        text: TextSpan(
          text: text,
          style: style.copyWith(fontSize: size, height: 1),
        ),
        textDirection: TextDirection.ltr,
      )..layout(),
      up = size * 0.74,
      down = size * 0.22;

  final TextPainter _painter;

  @override
  double get width => _painter.width;
  @override
  final double up;
  @override
  final double down;

  @override
  void paint(Canvas canvas, Offset at) => _painter.paint(
    canvas,
    at.translate(
      0,
      -_painter.computeDistanceToActualBaseline(TextBaseline.alphabetic),
    ),
  );

  @override
  void dispose() => _painter.dispose();
}

class _Row extends _Box {
  _Row(this.parts);
  final List<_Box> parts;

  @override
  late final double width = parts.fold(0, (w, p) => w + p.width);
  @override
  late final double up = parts.fold(0, (h, p) => math.max(h, p.up));
  @override
  late final double down = parts.fold(0, (h, p) => math.max(h, p.down));

  @override
  void paint(Canvas canvas, Offset at) {
    for (final p in parts) {
      p.paint(canvas, at);
      at = at.translate(p.width, 0);
    }
  }

  @override
  void dispose() {
    for (final p in parts) {
      p.dispose();
    }
  }
}

class _Scripts extends _Box {
  _Scripts(this.base, this.sub, this.sup, double size) : _size = size;
  final _Box base;
  final _Box? sub;
  final _Box? sup;
  final double _size;

  /// How far the small text sits from the baseline: more for a tall base,
  /// and more when there is one above and one below that must not touch.
  bool get _both => sub != null && sup != null;
  late final double _rise = math.max(
    _size * (_both ? 0.44 : 0.36),
    base.up - _size * 0.36,
  );
  late final double _drop = math.max(
    _size * (_both ? 0.27 : 0.16),
    base.down - _size * 0.06,
  );

  @override
  late final double width =
      base.width + math.max(sub?.width ?? 0, sup?.width ?? 0) + _size * 0.06;
  @override
  late final double up = math.max(base.up, sup == null ? 0 : _rise + sup!.up);
  @override
  late final double down = math.max(
    base.down,
    sub == null ? 0 : _drop + sub!.down,
  );

  @override
  void paint(Canvas canvas, Offset at) {
    base.paint(canvas, at);
    final x = base.width + _size * 0.03;
    sup?.paint(canvas, at.translate(x, -_rise));
    sub?.paint(canvas, at.translate(x, _drop));
  }

  @override
  void dispose() {
    base.dispose();
    sub?.dispose();
    sup?.dispose();
  }
}

/// Two boxes one over the other, with a bar between them unless [bar] is off.
class _Stack extends _Box {
  _Stack(this.top, this.bottom, double size, this._ink, {this.bar = true})
    : _size = size;
  final _Box top;
  final _Box bottom;
  final double _size;
  final Color _ink;
  final bool bar;

  /// Height of the bar over the baseline: the middle of a minus sign.
  double get _axis => _size * 0.27;
  double get _gap => _size * (bar ? 0.16 : 0.06);

  @override
  late final double width =
      math.max(top.width, bottom.width) + _size * (bar ? 0.3 : 0.1);
  @override
  late final double up = _axis + _gap + top.down + top.up;
  @override
  late final double down = _gap + bottom.up + bottom.down - _axis;

  @override
  void paint(Canvas canvas, Offset at) {
    final y = at.dy - _axis;
    if (bar) {
      canvas.drawLine(
        Offset(at.dx + _size * 0.06, y),
        Offset(at.dx + width - _size * 0.06, y),
        Paint()
          ..color = _ink
          ..strokeWidth = math.max(1.1, _size * 0.065),
      );
    }
    double middle(_Box b) => at.dx + (width - b.width) / 2;
    top.paint(canvas, Offset(middle(top), y - _gap - top.down));
    bottom.paint(canvas, Offset(middle(bottom), y + _gap + bottom.up));
  }

  @override
  void dispose() {
    top.dispose();
    bottom.dispose();
  }
}

/// Base class for a box drawn around another one.
abstract class _Around extends _Box {
  _Around(this.body, this.size, Color ink)
    : pen = Paint()
        ..color = ink
        ..style = PaintingStyle.stroke
        ..strokeWidth = math.max(1.1, size * 0.07)
        ..strokeJoin = StrokeJoin.round
        ..strokeCap = StrokeCap.round;
  final _Box body;
  final double size;
  final Paint pen;

  @override
  void dispose() => body.dispose();
}

class _Root extends _Around {
  _Root(super.body, super.size, super.ink);

  double get _lead => size * 0.62;
  double get _gap => size * 0.16;

  @override
  double get width => _lead + body.width + size * 0.14;
  @override
  double get up => body.up + _gap + pen.strokeWidth;
  @override
  double get down => body.down + size * 0.04;

  @override
  void paint(Canvas canvas, Offset at) {
    final top = at.dy - body.up - _gap;
    final bottom = at.dy + body.down;
    final height = bottom - top;
    canvas.drawPath(
      Path()
        ..moveTo(at.dx + size * 0.04, bottom - height * 0.42)
        ..lineTo(at.dx + size * 0.16, bottom - height * 0.48)
        ..lineTo(at.dx + size * 0.32, bottom)
        ..lineTo(at.dx + size * 0.56, top)
        ..lineTo(at.dx + width - size * 0.06, top),
      pen,
    );
    body.paint(canvas, at.translate(_lead, 0));
  }
}

class _Parens extends _Around {
  _Parens(super.body, super.size, super.ink);

  double get _side => size * 0.34;

  @override
  double get width => body.width + _side * 2;
  @override
  double get up => body.up + size * 0.06;
  @override
  double get down => body.down + size * 0.06;

  @override
  void paint(Canvas canvas, Offset at) {
    final top = at.dy - up, bottom = at.dy + down;
    final middle = (top + bottom) / 2;
    void side(double edge, double bulge) => canvas.drawPath(
      Path()
        ..moveTo(edge, top)
        ..quadraticBezierTo(bulge, middle, edge, bottom),
      pen,
    );
    side(at.dx + _side * 0.85, at.dx - _side * 0.35);
    side(at.dx + width - _side * 0.85, at.dx + width + _side * 0.35);
    body.paint(canvas, at.translate(_side, 0));
  }
}

class _Accent extends _Around {
  _Accent(super.body, super.size, super.ink, this.kind, {required this.tall});
  final MathAccentKind kind;

  /// Over a capital letter the mark sits higher than over x or p.
  final bool tall;

  double get _letter => size * (tall ? 0.72 : 0.54);
  double get _rise => _letter + size * 0.14;

  /// An arrow is wider than its letter, so it gets room on both sides.
  double get _side => kind == MathAccentKind.vec ? size * 0.05 : 0;

  @override
  double get width => body.width + _side * 2;
  @override
  double get up => math.max(body.up, _rise + size * 0.18);
  @override
  double get down => body.down;

  @override
  void paint(Canvas canvas, Offset at) {
    at = at.translate(_side, 0);
    body.paint(canvas, at);
    final y = at.dy - _rise;
    final left = at.dx + body.width * 0.1;
    final right = at.dx + body.width * 0.92;
    final middle = (left + right) / 2;
    final path = Path();
    switch (kind) {
      case MathAccentKind.bar:
        path
          ..moveTo(left, y)
          ..lineTo(right, y);
      case MathAccentKind.hat:
        path
          ..moveTo(middle - size * 0.17, y + size * 0.03)
          ..lineTo(middle, y - size * 0.12)
          ..lineTo(middle + size * 0.17, y + size * 0.03);
      case MathAccentKind.vec:
        path
          ..moveTo(left, y - size * 0.03)
          ..lineTo(right, y - size * 0.03)
          ..moveTo(right - size * 0.13, y - size * 0.12)
          ..lineTo(right, y - size * 0.03)
          ..lineTo(right - size * 0.13, y + size * 0.06);
    }
    canvas.drawPath(path, pen);
  }
}

class _Proportional extends _Box {
  _Proportional(this.size, Color ink)
    : _pen = Paint()
        ..color = ink
        ..style = PaintingStyle.stroke
        ..strokeWidth = math.max(1.1, size * 0.08);
  final double size;
  final Paint _pen;

  @override
  double get width => size * 0.72;
  @override
  double get up => size * 0.5;
  @override
  double get down => 0;

  @override
  void paint(Canvas canvas, Offset at) {
    final y = at.dy - size * 0.27, h = size * 0.17;
    final left = at.dx + size * 0.04, right = at.dx + size * 0.68;
    final cross = at.dx + size * 0.38;
    canvas.drawPath(
      Path()
        ..moveTo(right, y - h)
        ..cubicTo(cross + h * 0.4, y - h, cross, y + h, left + h, y + h)
        ..cubicTo(left - h * 0.4, y + h, left - h * 0.4, y - h, left + h, y - h)
        ..cubicTo(cross, y - h, cross + h * 0.4, y + h, right, y + h),
      _pen,
    );
  }
}

/// A run of the formula that stays on one line.
class _Chunk {
  _Chunk(this.box, {this.breakBefore = false, this.sign = '', this.space});
  final _Box box;

  /// Whether a line may start here, when the formula does not fit on one.
  final bool breakBefore;

  /// The sign the run starts with, if any. An equals sign is the best place
  /// to break.
  final String sign;

  /// The space in front, left out at the start of a line.
  final _Box? space;

  double get width => box.width + (space?.width ?? 0);
}

class _Line {
  _Line(this.row, this.indent);
  final _Row row;
  final double indent;
  double get width => indent + row.width;
}

/// A formula (or a sentence with formulas in it) laid out at one text size,
/// broken over lines to fit a width.
class FormulaLayout {
  FormulaLayout._(this._chunks, this.size, this._prose);

  factory FormulaLayout(
    MathNode node, {
    required double size,
    required TextStyle style,
    bool prose = false,
  }) {
    final maker = _Maker(style, size);
    return FormulaLayout._(maker.chunks(node, prose: prose), size, prose);
  }

  final List<_Chunk> _chunks;
  final double size;
  final bool _prose;
  List<_Line> _lines = const [];
  double _width = 0;

  double get _leading => size * (_prose ? 0.3 : 0.36);

  /// The width on one line.
  late final double oneLine = _chunks.fold(0, (w, c) => w + c.width);

  /// The narrowest width that needs no cutting.
  late final double narrowest = _pack(0);

  double get height => _lines.fold<double>(
    _leading * (_lines.length - 1),
    (h, l) => h + l.row.up + l.row.down,
  );

  double get baseline => _lines.first.row.up;

  Size get extent => Size(_width, height);

  /// Breaks the formula to fit [maxWidth]: in front of equals signs if that
  /// is enough, or else wherever a line is full.
  void fit(double maxWidth) {
    if (oneLine > maxWidth && !_prose) {
      if (_pack(maxWidth, where: (c) => c.sign == '=') <= maxWidth) return;
    }
    _pack(maxWidth);
  }

  double _pack(double maxWidth, {bool Function(_Chunk)? where}) {
    final groups = <List<_Chunk>>[];
    for (final c in _chunks) {
      if (groups.isEmpty || (c.breakBefore && (where?.call(c) ?? true))) {
        groups.add([c]);
      } else {
        groups.last.add(c);
      }
    }
    final indent = _prose ? 0.0 : size * 0.9;
    final lines = <_Line>[];
    var current = <_Box>[];
    var used = 0.0;
    void close() {
      if (current.isEmpty) return;
      lines.add(_Line(_Row(current), lines.isEmpty ? 0 : indent));
      current = [];
    }

    for (final g in groups) {
      final w = g.fold<double>(0, (w, c) => w + c.width);
      if (current.isNotEmpty && used + w > maxWidth + 0.01) {
        close();
        used = indent;
      }
      for (final c in g) {
        if (c.space != null && current.isNotEmpty) current.add(c.space!);
        current.add(c.box);
      }
      used += w;
    }
    close();
    _lines = lines;
    return _width = lines.fold<double>(0, (w, l) => math.max(w, l.width));
  }

  void paint(Canvas canvas, Offset at) {
    var y = at.dy;
    for (final l in _lines) {
      l.row.paint(canvas, Offset(at.dx + l.indent, y + l.row.up));
      y += l.row.up + l.row.down + _leading;
    }
  }

  void dispose() {
    for (final c in _chunks) {
      c.box.dispose();
      c.space?.dispose();
    }
  }
}

class _Maker {
  _Maker(this.style, this.full);
  final TextStyle style;
  final double full;

  Color get _ink => style.color ?? const Color(0xFF000000);

  /// Small text never drops under two thirds of the formula's own size.
  double _smaller(double size, double by) => math.max(size * by, full * 0.66);

  static final _operator = RegExp(r'^[=+−×±≤·]');
  static final _word = RegExp(r'^[(“]?[A-Za-z]{2,}');

  List<_Chunk> chunks(MathNode node, {required bool prose}) {
    final parts = node is MathRow ? node.children : [node];
    final out = <_Chunk>[];
    var depth = 0;
    var afterComma = false;
    for (final part in parts) {
      if (part is! MathText) {
        out.add(_Chunk(box(part, full)));
        afterComma = false;
        continue;
      }
      // Words with the space after them; a line can start at a sign, at a
      // word, or after a comma, but not inside "(x − y)".
      for (final m in RegExp(r' *[^ ]+ *| +').allMatches(part.text)) {
        final word = m.group(0)!;
        final bare = word.trim();
        final ahead = word.length - word.trimLeft().length;
        final starts =
            word.startsWith(' ') ||
            (m.start > 0 && part.text[m.start - 1] == ' ') ||
            m.start == 0 && out.isNotEmpty && _operator.hasMatch(bare);
        final may =
            prose ||
            afterComma ||
            _word.hasMatch(bare) ||
            (depth == 0 && _operator.hasMatch(bare));
        out.add(
          _Chunk(
            _Glyphs(word.substring(ahead), full, style),
            breakBefore: starts && may,
            sign: _operator.stringMatch(bare) ?? '',
            space: ahead == 0
                ? null
                : _Glyphs(word.substring(0, ahead), full, style),
          ),
        );
        depth += '('.allMatches(word).length - ')'.allMatches(word).length;
        if (bare.isNotEmpty) afterComma = bare.endsWith(',');
      }
    }
    return out;
  }

  _Box box(MathNode node, double size) {
    switch (node) {
      case MathText(:final text):
        return _Glyphs(text, size, style);
      case MathRow(:final children):
        return _Row([for (final c in children) box(c, size)]);
      case MathScript(:final base, :final sub, :final sup):
        final small = _smaller(size, 0.68);
        return _Scripts(
          box(base, size),
          sub == null ? null : box(sub, small),
          sup == null ? null : box(sup, small),
          size,
        );
      case MathFraction(:final top, :final bottom):
        final inner = _smaller(size, 0.9);
        return _Stack(box(top, inner), box(bottom, inner), size, _ink);
      case MathChoose(:final top, :final bottom):
        final inner = _smaller(size, 0.8);
        return _Parens(
          _Stack(box(top, inner), box(bottom, inner), size, _ink, bar: false),
          size,
          _ink,
        );
      case MathRoot(:final body):
        return _Root(box(body, size), size, _ink);
      case MathParen(:final body):
        return _Parens(box(body, size), size, _ink);
      case MathAccent(:final kind, :final body):
        return _Accent(
          box(body, size),
          size,
          _ink,
          kind,
          tall: body is! MathText || body.text != body.text.toLowerCase(),
        );
      case MathProportional():
        return _Proportional(size, _ink);
    }
  }
}
