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

// Phone previews (360 logical pixels wide, 3x) of the maps that the AP Human
// Geography questions ask students to read: a choropleth map, a dot map, a
// map of graduated circles, an isoline map and a cartogram of an invented
// country, a map of towns on a grid with a scale bar and a north arrow, and
// maps of real states with the members of an organization shaded.
//
// The figures are test/fixtures/map_figures.json, written by
// `python3 tools/audit/map_figures.py fixture`: a list of
// {name, tier, prompt, answer, figure}. Each is shot in the light theme as
// build/previews/map_<name>.png, with its question above it and its answer
// below it so that the picture can be judged against what is asked of it;
// some are shot again in the dark theme as map_<name>_dark.png.
//
//   flutter test --tags screenshots test/screenshots/map_figures_preview_test.dart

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

/// Figures also shot in the dark theme: a map shaded in three classes, a
/// dot map, and the grid with its scale bar.
const _alsoDark = {'mf_choropleth', 'mf_dot_map', 'mf_scale', 'mf_org_map'};

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/map_figures.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('map figure previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    // Tall enough for the tallest map (about 210 pixels high) under the
    // longest question, with its answer below.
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
        await _shoot(tester, 'map_$name${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
