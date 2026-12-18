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

// Phone previews (360 logical pixels wide, 3x) of every kind of figure a
// question can show: graphs (a smooth curve with a shaded area, a piecewise
// function, cost curves, a histogram, bar charts, box plots, a dot plot) and
// diagrams (a free-body diagram, circuits, a food web, a nutrient cycle,
// layers, trees, a pedigree, Venn diagrams, a network, a flowchart, rings,
// sectors, particles). The figures are test/fixtures/figures_demo.json,
// written by tools/make_figures_demo.py. Each is shot in the light theme as
// build/previews/figure_<name>.png; some again in the dark theme as
// figure_<name>_dark.png.
//
//   flutter test --tags screenshots test/screenshots/figures_preview_test.dart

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

/// Figures also shot in the dark theme: one of each way of drawing.
const _alsoDark = {
  'cost_curves',
  'surplus',
  'piecewise',
  'grouped_bars',
  'line_graph',
  'boxplots',
  'circuit',
  'food_web',
  'cycle',
  'pyramid',
  'pedigree',
  'venn',
  'flowchart',
  'sectors',
  'particles_mix',
  'elements',
  'map',
};

void main() {
  final figures =
      (jsonDecode(File('test/fixtures/figures_demo.json').readAsStringSync())
              as Map)
          .cast<String, dynamic>();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('figure previews', skip: !kRealFontsAvailable, (tester) async {
    // The screen is only as tall as the tallest figure needs, so that the
    // pictures are quick to look through.
    tester.view.physicalSize = const Size(360, 560);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    for (final entry in figures.entries) {
      final figure = (entry.value as Map).cast<String, dynamic>();
      for (final dark in [false, if (_alsoDark.contains(entry.key)) true]) {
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
                    children: [FigureView(figure: figure)],
                  ),
                ),
              ),
            ),
          ),
        );
        await _shoot(tester, 'figure_${entry.key}${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: entry.key);
      }
    }
  });
}
