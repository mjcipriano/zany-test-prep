@Tags(['screenshots'])
library;

import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/fonts.dart';
import '../helpers/pump_app.dart';

// Phone previews (360 logical pixels wide, 2x, the whole page) of the questions written
// topic by topic for the AP courses in v3.21: for each course one of every kind of source
// (table, figure, text, picture, set, none), as build/previews/topic_<exam>_<kind>.png.
//
//   flutter test --tags screenshots test/screenshots/topics_preview_test.dart

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  final exams = [
    for (final f in Directory('assets/content').listSync())
      if (f.path.contains('/ap') && f.path.endsWith('.bank.json'))
        f.uri.pathSegments.last.split('.').first,
  ]..sort();

  for (final exam in exams) {
    testWidgets(exam, skip: !kRealFontsAvailable, (tester) async {
      tester.view.physicalSize = const Size(360, 1500);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.reset);
      final boundary = GlobalKey();
      final chosen = <String, Question>{};
      final all =
          jsonDecode(
                File('assets/content/$exam.bank.json').readAsStringSync(),
              )['questions']
              as List;
      for (final raw in all.cast<Map<String, dynamic>>()) {
        if (!(raw['tags'] as List).contains('by-topic')) continue;
        final kind = (raw['stimulus'] as Map?)?['type'] as String? ?? 'none';
        chosen.putIfAbsent(kind, () => Question.fromJson(raw));
      }
      for (final MapEntry(key: kind, value: question) in chosen.entries) {
        await tester.runAsync(() async {
          await tester.pumpWidget(
            RepaintBoundary(
              key: boundary,
              child: ProviderScope(
                overrides: testOverrides(MemoryStore()),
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
            ),
          );
          for (var i = 0; i < 4; i++) {
            await Future<void>.delayed(const Duration(milliseconds: 40));
            await tester.pump();
          }
        });
        await tester.pumpAndSettle();
        await tester.runAsync(() async {
          final render =
              boundary.currentContext!.findRenderObject()
                  as RenderRepaintBoundary;
          final image = await render.toImage(pixelRatio: 2.0);
          final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
          Directory('build/previews').createSync(recursive: true);
          File(
            'build/previews/topic_${exam}_$kind.png',
          ).writeAsBytesSync(bytes!.buffer.asUint8List());
          image.dispose();
        });
        expect(tester.takeException(), isNull, reason: '$exam $kind');
      }
    });
  }
}
