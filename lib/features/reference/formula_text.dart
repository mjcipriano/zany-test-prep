import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';

import '../../domain/models/formula.dart';
import 'formula_layout.dart';

/// Draws a formula written in the sheet markup, with real fractions, roots
/// and raised and lowered letters. A formula wider than its place breaks
/// before a sign; if one piece is still too wide (only at very large text
/// sizes) the text shrinks, never below the size at the default setting.
///
/// A screen reader hears the formula in words ([speakMath]) or [say].
class FormulaText extends StatelessWidget {
  const FormulaText(
    this.source, {
    super.key,
    this.style = const TextStyle(fontSize: 19),
    this.prose = false,
    this.say = '',
  });

  final String source;

  /// Size, weight and colour; the rest comes from the surrounding text.
  final TextStyle style;

  /// A sentence or label with some markup in it, rather than a formula.
  final bool prose;
  final String say;

  @override
  Widget build(BuildContext context) {
    final merged = formulaStyle(
      DefaultTextStyle.of(context).style.merge(style),
    ).copyWith(color: style.color ?? Theme.of(context).colorScheme.onSurface);
    final size = merged.fontSize ?? 19;
    return _Formula(
      source: source,
      style: merged,
      size: MediaQuery.textScalerOf(context).scale(size),
      smallest: size,
      prose: prose,
      label: say.isNotEmpty ? say : speakMath(source, prose: prose),
    );
  }
}

/// [text] as a plain [Text] when it has no markup, or as a [FormulaText].
class MaybeMath extends StatelessWidget {
  const MaybeMath(this.text, {super.key, this.style = const TextStyle()});

  final String text;
  final TextStyle style;

  @override
  Widget build(BuildContext context) => hasMathMarkup(text)
      ? FormulaText(text, style: style, prose: true)
      : Text(
          text,
          style: formulaStyle(DefaultTextStyle.of(context).style.merge(style)),
        );
}

class _Formula extends LeafRenderObjectWidget {
  const _Formula({
    required this.source,
    required this.style,
    required this.size,
    required this.smallest,
    required this.prose,
    required this.label,
  });

  final String source;
  final TextStyle style;
  final double size;
  final double smallest;
  final bool prose;
  final String label;

  @override
  RenderFormula createRenderObject(BuildContext context) =>
      RenderFormula._(this);

  @override
  void updateRenderObject(BuildContext context, RenderFormula renderObject) =>
      renderObject._update(this);
}

/// Lays a formula out itself (rather than in a `CustomPaint`), so that it can
/// say how wide it would like to be to the tables it sits in.
class RenderFormula extends RenderBox {
  RenderFormula._(this._w);

  _Formula _w;
  FormulaLayout? _layout;

  /// Whether the text had to be drawn smaller than asked to fit.
  bool get shrunk => _layout != null && _layout!.size < _w.size;

  /// Whether some of it is still outside the room it was given.
  bool get overflows => _layout != null && _layout!.extent.width > size.width;

  void _update(_Formula w) {
    final old = _w;
    _w = w;
    if (old.source != w.source ||
        old.style != w.style ||
        old.size != w.size ||
        old.prose != w.prose) {
      markNeedsLayout();
    }
    if (old.label != w.label) markNeedsSemanticsUpdate();
  }

  FormulaLayout _make(double maxWidth) {
    final node = parseMath(_w.source);
    var size = _w.size;
    var layout = FormulaLayout(
      node,
      size: size,
      style: _w.style,
      prose: _w.prose,
    );
    while (layout.narrowest > maxWidth && size > _w.smallest) {
      size = (size * 0.94).clamp(_w.smallest, size);
      layout.dispose();
      layout = FormulaLayout(
        node,
        size: size,
        style: _w.style,
        prose: _w.prose,
      );
    }
    layout.fit(maxWidth);
    return layout;
  }

  T _measure<T>(double maxWidth, T Function(FormulaLayout) read) {
    final layout = _make(maxWidth);
    final value = read(layout);
    layout.dispose();
    return value;
  }

  @override
  double computeMinIntrinsicWidth(double height) =>
      _measure(double.infinity, (l) => l.narrowest);

  @override
  double computeMaxIntrinsicWidth(double height) =>
      _measure(double.infinity, (l) => l.oneLine);

  @override
  double computeMinIntrinsicHeight(double width) =>
      _measure(width, (l) => l.height);

  @override
  double computeMaxIntrinsicHeight(double width) =>
      _measure(width, (l) => l.height);

  @override
  Size computeDryLayout(BoxConstraints constraints) =>
      _measure(constraints.maxWidth, (l) => constraints.constrain(l.extent));

  @override
  double? computeDryBaseline(
    BoxConstraints constraints,
    TextBaseline baseline,
  ) => _measure(constraints.maxWidth, (l) => l.baseline);

  @override
  double? computeDistanceToActualBaseline(TextBaseline baseline) =>
      _layout?.baseline;

  @override
  void performLayout() {
    _layout?.dispose();
    final layout = _layout = _make(constraints.maxWidth);
    size = constraints.constrain(layout.extent);
  }

  @override
  void paint(PaintingContext context, Offset offset) =>
      _layout!.paint(context.canvas, offset);

  @override
  bool hitTestSelf(Offset position) => true;

  @override
  void describeSemanticsConfiguration(SemanticsConfiguration config) {
    super.describeSemanticsConfiguration(config);
    config
      ..isSemanticBoundary = false
      ..label = _w.label
      ..textDirection = TextDirection.ltr;
  }

  @override
  void dispose() {
    _layout?.dispose();
    super.dispose();
  }
}
