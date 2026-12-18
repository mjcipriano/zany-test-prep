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

// Phone previews (360 logical pixels wide, 3x) of the graphs and diagrams that
// the AP Physics 1 questions ask students to read: one figure from every
// figure family (position, velocity and acceleration against time; free-body
// diagrams on a floor, on a ramp, with a pull at an angle and in a vertical
// circle; two blocks joined by a string; force against position and against
// time; a spring's force-extension line; an energy bar chart; a potential-
// energy curve; carts before and after a collision; a beam on a pivot;
// angular velocity and angular momentum against time; a position-time wave
// and an energy curve for an oscillator; a tank, a floating block, a
// pressure-depth line and a narrowing pipe; measured points with a best-fit
// line).
//
// The figures are test/fixtures/physics_figures.json, written by
// `python3 tools/audit/physics_figures.py fixture`: a list of
// {name, tier, prompt, answer, figure}. Each is shot in the light theme as
// build/previews/physics_<name>.png, with its question above it and its
// answer below it so that the picture can be judged against what is asked
// of it; some are shot again in the dark theme as physics_<name>_dark.png.
//
//   flutter test --tags screenshots test/screenshots/physics_figures_preview_test.dart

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

/// Figures also shot in the dark theme: one of each way of drawing (straight
/// pieces on a grid, a builder-made free-body diagram on a ramp, diagrams put
/// together from elements, grouped bars, a smooth curve with a dashed level
/// line, a wave).
const _alsoDark = {
  'pf_velocity_time',
  'pf_fbd_incline',
  'pf_fbd_loop',
  'pf_energy_bars',
  'pf_potential_curve',
  'pf_collision_carts',
  'pf_beam',
  'pf_shm_position',
};

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/physics_figures.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('physics figure previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    // Tall enough for the tallest figure (a graph or a vertical circle, about
    // 270 pixels high) under the longest question, with its answer below.
    tester.view.physicalSize = const Size(360, 720);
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
        await _shoot(tester, 'physics_$name${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
