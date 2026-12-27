@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/features/lessons/teaching_view.dart';

import '../helpers/a11y_harness.dart';
import '../helpers/adaptive_fixtures.dart';

// The hard tier's own teaching screens on a phone, 360 by 780: the plan and the
// worked example of one skill in each course, written to build/previews/ as
// `hard_<skill>_<page>.png`.
//
//   flutter test --tags screenshots test/screenshots/hard_lessons_preview_test.dart

const _lessons = {
  'apphysics1': ('motion_1d', false),
  'apcalcab': ('related_rates', false),
  'apstats': ('stat_t_intervals', true),
  'apcsp': ('csp_lists', false),
  'apush': ('apush_p8_cold_war', false),
  'apgov': ('gov_presidency', true),
  'apchem': ('rate_laws', false),
  'aplit': ('lit_poetics', false),
};

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  for (final MapEntry(key: exam, value: (skill, dark)) in _lessons.entries) {
    testWidgets('$exam $skill', skip: !kRealFontsAvailable, (tester) async {
      tester.view.physicalSize = const Size(360, 780);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      final lesson = realBundle(exam).lessons.firstWhere(
        (l) => l.skill == skill && l.difficulty.name == 'hard',
      );
      final key = GlobalKey();
      await tester.pumpWidget(
        MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: dark ? AppTheme.dark() : AppTheme.light(),
          home: RepaintBoundary(
            key: key,
            child: Scaffold(
              body: SafeArea(
                child: TeachingView(
                  title: lesson.title,
                  card: lesson.teachingCard,
                  onStart: () {},
                  onClose: () {},
                ),
              ),
            ),
          ),
        ),
      );
      for (var page = 1; page <= 3; page++) {
        await tester.pumpAndSettle();
        await tester.runAsync(() async {
          final boundary =
              key.currentContext!.findRenderObject() as RenderRepaintBoundary;
          final image = await boundary.toImage(pixelRatio: 2);
          final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
          File('build/previews/hard_${skill}_$page.png')
            ..createSync(recursive: true)
            ..writeAsBytesSync(bytes!.buffer.asUint8List());
          image.dispose();
        });
        await tester.drag(find.byType(PageView), const Offset(-340, 0));
      }
    });
  }
}
