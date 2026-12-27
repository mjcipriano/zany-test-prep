@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/reference_sheet.dart';
import 'package:zany_test_prep/features/reference/number_grid.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/free_response_fixtures.dart';
import '../helpers/pump_app.dart';

// Previews of the reference sheets (360 logical pixels wide, 2x) into
// build/previews/, light and dark: every section of every sheet on its own
// page, the sheet over a lesson question, a practice test and a free-response
// task, the Home entry, and large text.
//
//   flutter test --tags screenshots test/screenshots/reference_preview_test.dart

final _outDir = Directory('build/previews');
final _boundaryKey = GlobalKey();

/// An exam for each sheet.
const _exams = [
  'sat', 'apstats', 'apphysics1', 'apchem', 'apbio', 'apes', 'apcsp', //
];

Future<void> _shoot(WidgetTester tester, String name) async {
  await tester.pumpAndSettle();
  await tester.runAsync(() async {
    final boundary =
        _boundaryKey.currentContext!.findRenderObject()
            as RenderRepaintBoundary;
    final image = await boundary.toImage(pixelRatio: 2.0);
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

Future<ReferenceSheet> _sheet(String examId) async {
  final repo = testReferenceRepository();
  return repo.sheet((await repo.index())[examId]!.sheetId!);
}

Future<void> _pick(WidgetTester tester, String section) async {
  final chip = find.byKey(Key('reference-section-$section'));
  if (chip.evaluate().isEmpty) return;
  await tester.ensureVisible(chip);
  await tester.pumpAndSettle();
  await tester.tap(chip);
  await tester.pumpAndSettle();
}

/// The height that shows a whole section.
double _pageHeight(WidgetTester tester) {
  final list = tester
      .stateList<ScrollableState>(find.byType(Scrollable))
      .where((s) => s.position.axis == Axis.vertical)
      .last;
  final extra = list.position.maxScrollExtent;
  return tester.view.physicalSize.height + (extra.isFinite ? extra : 0);
}

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  for (final mode in [ThemeMode.light, ThemeMode.dark]) {
    final theme = mode.name;
    for (final examId in _exams) {
      testWidgets('$examId, $theme', skip: !kRealFontsAvailable, (
        tester,
      ) async {
        final sheet = await _sheet(examId);
        await _pump(tester, mode, examId);
        await openRoute(tester, '/reference');
        for (final s in sheet.sections) {
          await _pick(tester, s.id);
          final grid = s.items.any((i) => i is GridItem);
          // Twice, because the list guesses the height of what it has not
          // built yet.
          for (var i = 0; i < 2 && !grid; i++) {
            _height(tester, _pageHeight(tester));
            await tester.pumpAndSettle();
          }
          await _shoot(tester, 'ref_${sheet.id}_${s.id}_$theme');
          _height(tester, 780);
          await tester.pumpAndSettle();
        }
      });
    }

    testWidgets('over a question, $theme', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, mode, 'apchem');
      _height(tester, 1300);
      await _shoot(tester, 'ref_home_$theme');
      _height(tester, 780);
      await openRoute(tester, '/lesson/${firstLessonId(tester)}');
      await startQuiz(tester);
      await _shoot(tester, 'ref_lesson_button_$theme');
      await tester.tap(find.byTooltip('Reference sheet'));
      await _shoot(tester, 'ref_lesson_open_$theme');
      await tester.tap(find.bySemanticsLabel(RegExp('^Sodium,')));
      await _shoot(tester, 'ref_element_$theme');
    });

    testWidgets('in a practice test, $theme', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, mode, 'apstats');
      await openRoute(tester, '/test');
      await _shoot(tester, 'ref_test_intro_$theme');
      await tester.ensureVisible(find.text('Begin test'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Begin test'));
      await tester.pumpAndSettle();
      await _shoot(tester, 'ref_test_button_$theme');
      await tester.tap(find.byTooltip('Reference sheet'));
      await tester.pumpAndSettle();
      await _pick(tester, 'z');
      final grid = find.byType(NumberGrid);
      await tester.drag(grid, const Offset(0, -1500));
      await tester.pumpAndSettle();
      await tester.drag(grid, const Offset(-180, 0));
      await tester.pumpAndSettle();
      await tester.tap(find.text('.9750').first);
      await tester.pump(const Duration(seconds: 65));
      await _shoot(tester, 'ref_test_open_$theme');
    });

    testWidgets('in free response, $theme', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, mode, 'apphysics1');
      await openRoute(tester, '/free-response/frq-cart');
      await _shoot(tester, 'ref_frq_button_$theme');
    });
  }

  for (final (exam, section, scale) in [
    ('sat', 'flat', 2.0),
    ('apstats', 'sampling', 2.0),
    ('apstats', 't', 2.0),
    ('apchem', 'elements', 1.6),
    ('apphysics1', 'geometry', 2.0),
    ('apcsp', 'control', 1.6),
  ]) {
    testWidgets('large text $exam $section', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, ThemeMode.light, exam, textScale: scale);
      await openRoute(tester, '/reference');
      await _pick(tester, section);
      if (section != 't') _height(tester, 1700);
      await _shoot(tester, 'ref_large_${exam}_$section');
    });
  }
}
