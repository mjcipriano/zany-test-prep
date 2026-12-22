@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';

// Previews of the free-response screens (360 logical pixels wide, 3x) into
// build/previews/: the home entry, the list, a task with seven documents, a
// task with a figure, and the scoring view, in the light and dark themes. The
// `_page` shots use a tall window to show a whole page at once.
//
//   flutter test --tags screenshots test/screenshots/frq_preview_test.dart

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

Future<void> _pump(
  WidgetTester tester,
  ThemeMode mode,
  String examId, {
  double textScale = 1.0,
}) => pumpPhone(
  tester,
  store: a11yStore(examId: examId, themeMode: mode, diagnosticDone: true),
  textScale: textScale,
  boundaryKey: _boundaryKey,
  content: repositoryWithTasks(),
);

void _height(WidgetTester tester, double height) =>
    tester.view.physicalSize = Size(360, height);

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  for (final mode in [ThemeMode.light, ThemeMode.dark]) {
    final theme = mode.name;

    testWidgets('list and documents, $theme', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, mode, 'apush');
      _height(tester, 1100);
      await _shoot(tester, 'frq_home_$theme');
      _height(tester, 780);
      await openRoute(tester, '/free-response/saq-ten-hours');
      await tapKey(tester, 'frq-show-guide');
      await tapKey(tester, 'frq-row-A.0');
      await tapKey(tester, 'frq-row-C.0');
      await tester.tap(find.text('Save score'));
      await _shoot(tester, 'frq_saved_$theme');
      await tester.tap(find.text('Done'));
      await tester.pumpAndSettle();

      await openRoute(tester, '/free-response/dbq-mill-town');
      await _shoot(tester, 'frq_documents_top_$theme');
      await tester.tap(find.byKey(const Key('frq-clock')));
      await tester.pump(const Duration(seconds: 754));
      _height(tester, 1900);
      await _shoot(tester, 'frq_documents_page_$theme');
      _height(tester, 780);
      await tester.tap(find.text('Sources'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Open all').last);
      _height(tester, 2600);
      await _shoot(tester, 'frq_documents_open_$theme');
      _height(tester, 780);
      await tester.pumpAndSettle();
      await tester.tap(find.byTooltip('Back to the task'));
      await tester.pumpAndSettle();
      final field = find.byKey(const Key('frq-response-A'));
      await reveal(tester, field);
      await tester.enterText(
        field,
        'Factory work changed the hours people kept more than the power they '
        'had.\n\nIn Document 1 a mill hand writes home about the bell.',
      );
      await tapKey(tester, 'frq-show-guide');
      for (final row in [0, 1, 2, 4]) {
        await tapKey(tester, 'frq-row-A.$row');
      }
      await _shoot(tester, 'frq_scoring_$theme');
      await tapKey(tester, 'frq-answer-A');
      _height(tester, 2500);
      await _shoot(tester, 'frq_scoring_page_$theme');
      _height(tester, 780);
      await tester.pumpAndSettle();
      await tester.pageBack();
      await tester.pumpAndSettle();
      await openRoute(tester, '/free-response');
      await _shoot(tester, 'frq_list_$theme');
    });

    testWidgets('a task with a figure, $theme', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, mode, 'apphysics1');
      await openRoute(tester, '/free-response/frq-cart');
      _height(tester, 1500);
      await _shoot(tester, 'frq_figure_page_$theme');
      await tapKey(tester, 'frq-show-guide');
      await tapKey(tester, 'frq-answer-A(ii)');
      _height(tester, 2000);
      await _shoot(tester, 'frq_figure_scoring_$theme');
    });

    testWidgets('a task with programs, $theme', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, mode, 'apcsp');
      await openRoute(tester, '/free-response/written-tally');
      await tester.tap(find.text('Sources'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Open all').last);
      _height(tester, 1300);
      await _shoot(tester, 'frq_code_sources_$theme');
      _height(tester, 780);
      await tester.pumpAndSettle();
      await tester.tap(find.byTooltip('Back to the task'));
      await tester.pumpAndSettle();
      await tapKey(tester, 'frq-show-guide');
      await tapKey(tester, 'frq-answer-B');
      _height(tester, 1400);
      await _shoot(tester, 'frq_code_scoring_$theme');
    });
  }

  testWidgets('large text', skip: !kRealFontsAvailable, (tester) async {
    await _pump(tester, ThemeMode.light, 'apush', textScale: 1.5);
    await openRoute(tester, '/free-response/dbq-mill-town');
    await tester.tap(find.byKey(const Key('frq-clock')));
    await tester.pump(const Duration(minutes: 61));
    await _shoot(tester, 'frq_documents_large_text');
    await tapKey(tester, 'frq-show-guide');
    await tapKey(tester, 'frq-row-A.0');
    await _shoot(tester, 'frq_scoring_large_text');
  });
}
