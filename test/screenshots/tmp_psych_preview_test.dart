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
  'appsych': {
    'threshold_curve_hard': 'appsych-psy-psy-brain-hard-d0003',
    'threshold_curve_medium': 'appsych-psy-psy-brain-medium-d0003',
    'weber_medium': 'appsych-psy-psy-brain-medium-d0007',
    'twin_table_hard': 'appsych-psy-psy-disorders-hard-d0001',
    'ratio_iq_hard': 'appsych-psy-psy-intelligence-hard-d0006',
    'schedule_graph_easy': 'appsych-psy-psy-learning-easy-d0005',
    'schedule_graph_hard': 'appsych-psy-psy-learning-hard-d0005',
    'schedule_graph_medium': 'appsych-psy-psy-learning-medium-d0005',
    'forgetting_curve_easy': 'appsych-psy-psy-memory-easy-d0007',
    'forgetting_curve_hard': 'appsych-psy-psy-memory-hard-d0007',
    'forgetting_curve_medium': 'appsych-psy-psy-memory-medium-d0007',
    'framing_table_hard': 'appsych-psy-psy-perception-hard-d0001',
    'framing_table_medium': 'appsych-psy-psy-perception-medium-d0001',
    'effect_table_hard': 'appsych-psy-psy-research-hard-d0018',
    'effect_table_medium': 'appsych-psy-psy-research-medium-d0018',
    'clusters': 'appsych-psy-topic-clusters-q01',
    'faces': 'appsych-psy-topic-faces-from-far-away-q02',
    'five_fears': 'appsych-psy-topic-five-fears-q01',
    'six_futures': 'appsych-psy-topic-four-students-four-futures-q01',
    'memory_rows': 'appsych-psy-topic-how-much-how-long-q01',
    'learner': 'appsych-psy-topic-the-learner-in-the-next-room-q01',
    'long_siege': 'appsych-psy-topic-the-long-siege-q01',
    'siege2': 'appsych-psy-topic-the-long-siege-q02',
    'swim': 'appsych-psy-topic-the-swim-team-q02',
    'siblings': 'appsych-psy-topic-twins-raised-apart-q01',
    'two_humps': 'appsych-psy-topic-two-humps-q01',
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
        await _shoot(tester, 'psy_${exam.key}_${entry.key}');
        expect(tester.takeException(), isNull, reason: entry.key);
      }
    });
  }
}
