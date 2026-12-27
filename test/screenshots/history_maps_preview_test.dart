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

// Phone previews (360 logical pixels wide, 3x) of the maps of the past, in the
// light and the dark theme, as build/previews/history_<name>[_dark].png.
//
// The figures are test/fixtures/history_maps.json, written by
// `python3 tools/audit/history_maps.py`: a list of {name, figure}.
//
//   flutter test --tags screenshots test/screenshots/history_maps_preview_test.dart

final _outDir = Directory('build/previews');
final _boundaryKey = GlobalKey();

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/history_maps.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('history map previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    for (final entry in entries) {
      final figure = (entry['figure'] as Map).cast<String, dynamic>();
      for (final dark in [false, true]) {
        await tester.pumpWidget(
          MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: dark ? AppTheme.dark() : AppTheme.light(),
            home: Scaffold(
              body: SafeArea(
                child: SingleChildScrollView(
                  child: RepaintBoundary(
                    key: _boundaryKey,
                    child: ColoredBox(
                      color: dark ? Colors.black : Colors.white,
                      child: Padding(
                        padding: kPagePadding,
                        child: FigureView(figure: figure),
                      ),
                    ),
                  ),
                ),
              ),
            ),
          ),
        );
        await tester.pumpAndSettle();
        await tester.runAsync(() async {
          final boundary =
              _boundaryKey.currentContext!.findRenderObject()
                  as RenderRepaintBoundary;
          final image = await boundary.toImage(pixelRatio: 3.0);
          final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
          _outDir.createSync(recursive: true);
          File(
            '${_outDir.path}/history_${entry['name']}${dark ? '_dark' : ''}.png',
          ).writeAsBytesSync(bytes!.buffer.asUint8List());
          image.dispose();
        });
        expect(tester.takeException(), isNull, reason: '${entry['name']}');
      }
    }
  });
}
