@Tags(['screenshots'])
library;

import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/features/lessons/figure_view.dart';

import '../helpers/fonts.dart';

// Phone previews (360 logical pixels wide, 3x) of the graphs that the AP
// Calculus AB/BC and AP Precalculus questions ask students to read: one
// figure from every graph family (limits at a jump or a hole, asymptotes,
// corners and cusps, the graph of f', an accumulation function's line
// segments and semicircle, a shaded region between curves, a velocity graph,
// a slope field, a logistic curve, a parametric curve with its direction,
// polar curves with shaded regions, a polynomial, a rational function with a
// hole, a sinusoid with ticks in multiples of pi, a residual plot).
//
// The figures are test/fixtures/math_graphs.json, written by
// `python3 tools/audit/math_graphs.py fixture`: a list of
// {name, tier, prompt, answer, figure}. Each is shot in the light theme as
// build/previews/math_<name>.png, with its question above it so that the
// picture can be judged against what is asked of it; some are shot again in
// the dark theme as math_<name>_dark.png.
//
//   flutter test --tags screenshots test/screenshots/math_graphs_preview_test.dart

final _outDir = Directory('build/previews');
final _boundaryKey = GlobalKey();

Future<void> _shoot(WidgetTester tester, String name) async {
  await tester.pumpAndSettle();
  await tester.runAsync(() async {
    final boundary =
        _boundaryKey.currentContext!.findRenderObject()
            as RenderRepaintBoundary;
    final image = await boundary.toImage(pixelRatio: 3.0);
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    _outDir.createSync(recursive: true);
    File(
      '${_outDir.path}/$name.png',
    ).writeAsBytesSync(bytes!.buffer.asUint8List());
    image.dispose();
  });
}

/// Figures also shot in the dark theme: one of each way of drawing (pieces
/// with open and closed circles, a shaded region between two curves, line
/// segments with a semicircle, a slope field, a curve with arrowheads on a
/// plane drawn to scale, a polar grid with a shaded region, custom ticks).
const _alsoDark = {
  'gl_limits',
  'gb_area_between',
  'gi_accumulation',
  'gs_slope_field',
  'gp_parametric',
  'gp_polar_curve',
  'pg_sinusoid',
  'pg_exp_log',
};

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/math_graphs.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('graph-reading figure previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    // Tall enough for the tallest figure (a polar grid, 300 units high) under
    // its question.
    tester.view.physicalSize = const Size(360, 640);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    for (final entry in entries) {
      final name = entry['name'] as String;
      final figure = (entry['figure'] as Map).cast<String, dynamic>();
      for (final dark in [false, if (_alsoDark.contains(name)) true]) {
        await tester.pumpWidget(
          RepaintBoundary(
            key: _boundaryKey,
            child: MaterialApp(
              debugShowCheckedModeBanner: false,
              theme: dark ? AppTheme.dark() : AppTheme.light(),
              home: Scaffold(
                body: SafeArea(
                  child: ListView(
                    padding: kPagePadding,
                    children: [
                      Text('${entry['prompt']}'),
                      const SizedBox(height: 12),
                      FigureView(figure: figure),
                      const SizedBox(height: 12),
                      Text('Answer: ${entry['answer']}'),
                    ],
                  ),
                ),
              ),
            ),
          ),
        );
        await _shoot(tester, 'math_$name${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
