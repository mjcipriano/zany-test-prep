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

// Phone previews (360 logical pixels wide, 3x) of the AP questions on data and
// the reasoning questions: one of each kind of graph, diagram, table and
// program. Each shot is the whole scrolling column. Written to build/previews/.
//
//   flutter test --tags screenshots test/screenshots/ap_data_preview_test.dart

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
  'apstats': {
    'seg': 'apstats-stat-stat-probability-easy-d0001',
    'mosaic': 'apstats-stat-stat-probability-hard-d0005',
    'intervals': 'apstats-stat-stat-ci-proportion-easy-d0001',
    'pie': 'apstats-stat-stat-describing-hard-d0014',
    'trunc': 'apstats-stat-stat-describing-hard-d0015',
    'bars2': 'apstats-stat-stat-describing-medium-d0009',
    'box': 'apstats-stat-stat-describing-easy-d0022',
    'back': 'apstats-stat-stat-describing-hard-d0034',
    'random': 'apstats-stat-stat-sampling-dist-medium-d0001',
    'hist': 'apstats-stat-stat-describing-hard-d0021',
    'chi': 'apstats-stat-stat-chi-square-medium-d0001',
    'vine': 'apstats-stat-topic-vine-residuals-q01',
    'cereal': 'apstats-stat-topic-cereal-boxes-q01',
  },
};

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  for (final exam in _ids.entries) {
    testWidgets('${exam.key} data previews', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      final bundle = realBundle(exam.key);
      addTearDown(tester.view.reset);
      tester.view.devicePixelRatio = 1.0;
      tester.view.physicalSize = const Size(360, 1100);
      for (final entry in exam.value.entries) {
        final question = bundle.questions.firstWhere(
          (q) => q.id == entry.value,
        );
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
        await _shoot(tester, 'data_${exam.key}_${entry.key}');
        expect(tester.takeException(), isNull, reason: entry.key);
      }
    });
  }
}
