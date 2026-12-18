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

// Phone previews (360 logical pixels wide, 3x) of the diagrams and graphs that
// the AP Environmental Science questions ask students to read: every food
// web, an energy pyramid, the water, carbon and nitrogen cycles with lettered
// and unlabelled arrows, a soil profile and the layers of the atmosphere,
// survivorship curves, the demographic transition, a temperature inversion
// and a pyramid of a toxin's concentration.
//
// The figures are test/fixtures/env_figures.json, written by
// `python3 tools/audit/env_figures.py fixture`: a list of
// {name, tier, prompt, answer, figure}. Each is shot in the light theme as
// build/previews/env_<name>.png, with its question above it and its answer
// below it so that the picture can be judged against what is asked of it;
// some are shot again in the dark theme as env_<name>_dark.png.
//
//   flutter test --tags screenshots test/screenshots/env_figures_preview_test.dart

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

/// Figures also shot in the dark theme: one of each way of drawing (a food
/// web, a pyramid, a ring of boxes and arrows, stacked layers, curves on a
/// tenfold scale, two lines with a legend).
const _alsoDark = {
  'ef_food_web',
  'ef_energy_pyramid',
  'ef_cycle',
  'ef_layers',
  'ef_survivorship',
  'ef_transition',
};

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/env_figures.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('environmental science figure previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    // Tall enough for the tallest figure (a graph about 270 pixels high) under
    // the longest question, with its answer below.
    tester.view.physicalSize = const Size(360, 800);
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
        await _shoot(tester, 'env_$name${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
