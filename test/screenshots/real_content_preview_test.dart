@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/free_response.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/adaptive_fixtures.dart';
import '../helpers/free_response_fixtures.dart';

// Phone previews (360 logical pixels wide) of the shipped content of version
// 3.19: every free-response task that has something drawn, before writing and
// with all its model answers open, and one question for each source set and
// each hard question that comes with something to look at. Each shot is the
// whole page. Written to build/previews/ as `real_*.png`.
//
//   flutter test --tags screenshots test/screenshots/real_content_preview_test.dart

final _outDir = Directory('build/previews');
final _boundaryKey = GlobalKey();

const _apExams = [
  'apcalcab',
  'apcalcbc',
  'apprecalc',
  'apstats',
  'apphysics1',
  'apchem',
  'apbio',
  'apes',
  'apush',
  'apworld',
  'apeuro',
  'apgov',
  'aphug',
  'appsych',
  'apmacro',
  'apmicro',
  'apcsp',
  'aplang',
  'aplit',
];

Future<void> _shoot(WidgetTester tester, String name) async {
  await tester.pumpAndSettle();
  await tester.runAsync(() async {
    final boundary =
        _boundaryKey.currentContext!.findRenderObject()
            as RenderRepaintBoundary;
    final image = await boundary.toImage(pixelRatio: 1.5);
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    _outDir.createSync(recursive: true);
    File(
      '${_outDir.path}/$name.png',
    ).writeAsBytesSync(bytes!.buffer.asUint8List());
    image.dispose();
  });
}

bool _drawn(Stimulus? s) =>
    s != null && (s.isFigure || s.isTable || s.parts.any(_drawn));

bool _hasDrawing(FreeResponseTask t) =>
    _drawn(t.stimulus) || t.parts.any((p) => _drawn(p.answerStimulus));

/// Which group a question belongs to, or null when it is not one of the kinds
/// shown here.
String? _group(Question q) {
  if (q.tags.contains('source-set')) {
    return q.tags.firstWhere((t) => t.startsWith('passage-set:'));
  }
  if (q.tags.contains('multistep') && _drawn(q.stimulus)) {
    final s = q.stimulus!;
    return '${q.skill} ${s.type} ${s.figure?['kind']}';
  }
  final third = q.tags.contains('batch:evidence') && _drawn(q.stimulus);
  return third ? 'graph ${q.stimulus!.type} ${q.difficulty.name}' : null;
}

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  for (final exam in _apExams) {
    testWidgets('$exam free response', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await pumpPhone(
        tester,
        store: a11yStore(examId: exam, diagnosticDone: true),
        boundaryKey: _boundaryKey,
      );
      for (final task in realBundle(exam).freeResponse.where(_hasDrawing)) {
        await openRoute(tester, '/free-response/${task.id}');
        tester.view.physicalSize = const Size(360, 3200);
        await _shoot(tester, 'real_frq_${exam}_${task.id}_task');
        await tapKey(tester, 'frq-show-guide');
        tester.view.physicalSize = const Size(360, 9000);
        await tester.pumpAndSettle();
        for (final part in task.parts.where((p) => p.hasAnswer)) {
          await tapKey(tester, 'frq-answer-${part.label}');
        }
        await _shoot(tester, 'real_frq_${exam}_${task.id}_guide');
        tester.view.physicalSize = const Size(360, 780);
        await tester.pumpAndSettle();
        appRouter(tester).go('/home');
        await tester.pumpAndSettle();
      }
    });
  }

  for (final exam in ['sat', 'act', ..._apExams]) {
    testWidgets('$exam questions', skip: !kRealFontsAvailable, (tester) async {
      addTearDown(tester.view.reset);
      tester.view.devicePixelRatio = 1.0;
      tester.view.physicalSize = const Size(360, 1500);
      final seen = <String>{};
      for (final question in realBundle(exam).questions) {
        final group = _group(question);
        if (group == null || !seen.add(group)) continue;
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
        await _shoot(tester, 'real_q_${question.id}');
        expect(tester.takeException(), isNull, reason: question.id);
      }
    });
  }
}
