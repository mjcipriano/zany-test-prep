@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/adaptive_fixtures.dart';
import '../helpers/fonts.dart';

// Phone previews (360 logical pixels wide, 3x) of the ACT forms that put a
// long stimulus above a question: a Science passage set (an introduction and
// its tables), an English essay with marked portions, and a Reading passage
// that comes with tables. Each question is
// shot twice: `_screen` is what a 780-pixel-tall phone shows first, `_whole`
// is the whole scrolling column. Written to build/previews/.
//
//   flutter test --tags screenshots test/screenshots/act_sets_preview_test.dart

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

const _ids = {
  'set_pendulum': 'act-science-set-pendulum-q05',
  'set_lake': 'act-science-set-lake-oxygen-q05',
  'set_frogs': 'act-science-set-marsh-frogs-q04',
  'set_soils': 'act-science-set-drying-soils-q04',
  'set_block': 'act-science-set-sliding-block-q03',
  'set_duckweed': 'act-science-set-duckweed-q03',
  'essay_lawn': 'act-english-essay-lawn-q09',
  'essay_tharp': 'act-english-essay-tharp-q07',
  'essay_bench': 'act-english-essay-bench-q06',
  'reading_tables': 'act-reading-passage-surtsey-q04',
};

void main() {
  final bundle = realBundle('act');
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('ACT set and essay previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    addTearDown(tester.view.reset);
    tester.view.devicePixelRatio = 1.0;
    for (final entry in _ids.entries) {
      final question = bundle.questions.firstWhere((q) => q.id == entry.value);
      for (final whole in [false, true]) {
        tester.view.physicalSize = Size(360, whole ? 2600 : 780);
        await tester.pumpWidget(
          RepaintBoundary(
            key: _boundaryKey,
            child: MaterialApp(
              debugShowCheckedModeBanner: false,
              theme: AppTheme.light(),
              home: Scaffold(
                body: SafeArea(
                  child: QuestionView(
                    question: question,
                    answered: false,
                    selectedChoiceId: null,
                    textController: TextEditingController(),
                    onSelectChoice: (_) {},
                  ),
                ),
              ),
            ),
          ),
        );
        await _shoot(tester, 'act_${entry.key}_${whole ? 'whole' : 'screen'}');
        expect(tester.takeException(), isNull, reason: entry.key);
      }
    }
  });
}
