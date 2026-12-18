@Tags(['screenshots'])
library;

import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/figure_view.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/fonts.dart';

final _outDir = Directory('build/previews/all');
final _boundaryKey = GlobalKey();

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

void main() {
  final entries =
      (jsonDecode(File('test/fixtures/all_new.json').readAsStringSync())
              as List)
          .map((e) => (e as Map).cast<String, dynamic>())
          .toList();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('every new figure', skip: !kRealFontsAvailable, (tester) async {
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    for (final entry in entries) {
      final name = entry['name'] as String;
      final isQuestion = entry.containsKey('question');
      tester.view.physicalSize = Size(360, isQuestion ? 760 : 470);
      for (final dark in [false, if (entry['dark'] == true) true]) {
        final Widget child = isQuestion
            ? QuestionView(
                question: Question.fromJson(
                  (entry['question'] as Map).cast<String, dynamic>(),
                ),
                answered: false,
                selectedChoiceId: null,
                textController: TextEditingController(),
                onSelectChoice: (_) {},
              )
            : ListView(
                padding: const EdgeInsets.all(8),
                children: [
                  FigureView(
                    figure: (entry['figure'] as Map).cast<String, dynamic>(),
                  ),
                ],
              );
        await tester.pumpWidget(
          RepaintBoundary(
            key: _boundaryKey,
            child: MaterialApp(
              debugShowCheckedModeBanner: false,
              theme: dark ? AppTheme.dark() : AppTheme.light(),
              home: Scaffold(body: SafeArea(child: child)),
            ),
          ),
        );
        await _shoot(tester, '$name${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: name);
      }
    }
  });
}
