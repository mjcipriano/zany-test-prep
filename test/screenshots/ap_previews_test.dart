@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';

import '../helpers/a11y_harness.dart';

// Phone-size previews of the AP courses (360x780 logical at 3x) into
// build/previews/:
//
//   flutter test --tags screenshots test/screenshots/ap_previews_test.dart

final _outDir = Directory('build/previews');
final _boundaryKey = GlobalKey();

Future<void> _shoot(WidgetTester tester, String name) async {
  await tester.pumpAndSettle();
  final providers = {
    for (final img in tester.widgetList<Image>(find.byType(Image))) img.image,
  };
  if (providers.isNotEmpty) {
    await tester.runAsync(() async {
      final ctx = _boundaryKey.currentContext!;
      for (final p in providers) {
        await precacheImage(p, ctx);
      }
    });
    await tester.pumpAndSettle();
  }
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

Future<void> _pump(WidgetTester tester, String examId, {double scale = 1}) =>
    pumpPhone(
      tester,
      textScale: scale,
      store: a11yStore(examId: examId, diagnosticDone: true),
      boundaryKey: _boundaryKey,
    );

void main() {
  setUpAll(loadRealFonts);

  testWidgets('exam picker', skip: !kRealFontsAvailable, (tester) async {
    await pumpPhone(
      tester,
      store: a11yOnboardingStore(),
      boundaryKey: _boundaryKey,
    );
    await tester.tap(find.text('Continue'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Continue'));
    await _shoot(tester, 'ap_exam_picker');
    await tester.drag(find.byType(Scrollable).first, const Offset(0, -500));
    await _shoot(tester, 'ap_exam_picker_scrolled');
  });

  for (final exam in ['apcalcab', 'apchem', 'apush', 'appsych', 'apworld']) {
    testWidgets('$exam home and lesson', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      await _pump(tester, exam);
      await _shoot(tester, 'ap_${exam}_home');
      await tester.drag(find.byType(Scrollable).first, const Offset(0, -520));
      await _shoot(tester, 'ap_${exam}_home_path');
      await openRoute(tester, '/lesson/${firstLessonId(tester)}');
      await _shoot(tester, 'ap_${exam}_mini_lesson');
      await startQuiz(tester);
      await _shoot(tester, 'ap_${exam}_question');
      await scrollToChoices(tester);
      await tapChoiceA(tester);
      await tester.tap(find.text('Check'));
      await _shoot(tester, 'ap_${exam}_feedback');
    });
  }

  testWidgets('AP Physics 1 practice test', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    await _pump(tester, 'apphysics1');
    await openRoute(tester, '/test');
    await _shoot(tester, 'ap_apphysics1_test_intro');
    await tester.tap(find.text('Begin test'));
    await _shoot(tester, 'ap_apphysics1_test_question');
  });

  testWidgets('AP home at large text', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    await _pump(tester, 'apphysics1', scale: 2);
    await _shoot(tester, 'ap_apphysics1_home_text2x');
  });
}
