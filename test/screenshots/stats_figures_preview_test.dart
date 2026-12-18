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
// Statistics questions ask students to read: one figure from every graph
// family (a histogram, a dot plot, two box plots on one axis, a normal curve
// with a shaded part, the bars of a probability distribution with one left
// off, a dot plot of simulated results, a scatterplot with labelled points and
// a residual plot), and a scatterplot with its least-squares line.
//
// The figures are test/fixtures/stats_figures.json, written by
// `python3 tools/audit/stats_figures.py fixture`: a list of
// {name, tier, prompt, answer, figure}. Each is shot in the light theme as
// build/previews/stats_<name>.png, with its question above it and its answer
// below it so that the picture can be judged against what is asked of it;
// some are shot again in the dark theme as stats_<name>_dark.png.
//
//   flutter test --tags screenshots test/screenshots/stats_figures_preview_test.dart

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

/// Figures also shot in the dark theme: one of each way of drawing (bars on
/// a count axis, stacked dots, boxes and whiskers, a shaded curve, points with
/// a reference line).
const _alsoDark = {
  'sf_histogram',
  'sf_dotplot',
  'sf_boxplot',
  'sf_normal',
  'sf_regression',
};

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/stats_figures.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('statistics figure previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    // Tall enough for the tallest figure (a graph about 270 pixels high) under
    // the longest question, with its answer below.
    tester.view.physicalSize = const Size(360, 760);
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
        await _shoot(tester, 'stats_$name${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
