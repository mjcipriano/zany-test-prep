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

// Phone previews of the questions that ask which fact goes against a claim about a
// table, before and after an answer, as build/previews/claim_<family>_<tier>.png.
//
//   flutter test --tags screenshots test/screenshots/table_claims_preview_test.dart

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('table claims', skip: !kRealFontsAvailable, (tester) async {
    tester.view.physicalSize = const Size(360, 1060);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    final boundary = GlobalKey();
    final chosen = <String, Question>{};
    final all = jsonDecode(
      File('assets/content/sat.bank.json').readAsStringSync(),
    );
    for (final raw in all['questions'] as List) {
      for (final family in ['qe_undermine', 'qe_contradict_year']) {
        if ((raw['tags'] as List).contains('family:$family')) {
          chosen.putIfAbsent(
            '${family}_${raw['difficulty']}',
            () => Question.fromJson(raw as Map<String, dynamic>),
          );
        }
      }
    }
    expect(chosen, hasLength(6));
    for (final MapEntry(key: name, value: question) in chosen.entries) {
      for (final answered in [false, true]) {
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
                        answered: answered,
                        selectedChoiceId: answered
                            ? question.correctChoice
                            : null,
                        textController: TextEditingController(),
                        onSelectChoice: (_) {},
                      ),
                    ),
                  ),
                ),
              ),
            ),
          );
        });
        await tester.pumpAndSettle();
        await tester.runAsync(() async {
          final render =
              boundary.currentContext!.findRenderObject()
                  as RenderRepaintBoundary;
          final image = await render.toImage(pixelRatio: 3.0);
          final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
          Directory('build/previews').createSync(recursive: true);
          File(
            'build/previews/claim_$name${answered ? '_answered' : ''}.png',
          ).writeAsBytesSync(bytes!.buffer.asUint8List());
          image.dispose();
        });
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
