@Tags(['screenshots'])
library;

import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/image_card.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';
import 'package:zany_test_prep/features/settings/about_screen.dart';
import 'package:zany_test_prep/features/settings/credits_screen.dart';

import '../helpers/fonts.dart';
import '../helpers/pump_app.dart';

// Phone previews (360 logical pixels wide, 3x) of the pictures used as
// sources, as build/previews/image_<id>[_dark|_full|_large].png, and of the
// credits screen. Every picture of the bundled question sets is shot with its
// first question, so that a writer sees what a student will see.
//
//   flutter test --tags screenshots test/screenshots/image_sources_preview_test.dart

final _outDir = Directory('build/previews');
final _boundary = GlobalKey();

Future<void> _shoot(WidgetTester tester, String name) async {
  await tester.runAsync(() async {
    final render =
        _boundary.currentContext!.findRenderObject() as RenderRepaintBoundary;
    final image = await render.toImage(pixelRatio: 3.0);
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
  Widget home, {
  bool dark = false,
}) async {
  await tester.runAsync(() async {
    await tester.pumpWidget(
      RepaintBoundary(
        key: _boundary,
        child: ProviderScope(
          overrides: testOverrides(MemoryStore()),
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: dark ? AppTheme.dark() : AppTheme.light(),
            home: home,
          ),
        ),
      ),
    );
    for (var i = 0; i < 6; i++) {
      await Future<void>.delayed(const Duration(milliseconds: 40));
      await tester.pump();
    }
  });
  await tester.pumpAndSettle();
}

/// The first question on each picture, in the exam's own questions.
Map<String, Question> _pictured() {
  final out = <String, Question>{};
  for (final file in [
    for (final exam in ['apush', 'apworld', 'apeuro'])
      for (final part in ['bundle', 'bank'])
        File('assets/content/$exam.$part.json'),
  ]) {
    final questions = jsonDecode(file.readAsStringSync())['questions'] as List;
    for (final q in questions) {
      final question = Question.fromJson(q as Map<String, dynamic>);
      final s = question.stimulus;
      for (final part in [?s, ...?s?.parts]) {
        final id = part.image?.id;
        if (id != null) out.putIfAbsent(id, () => question);
      }
    }
  }
  return out;
}

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('pictures', skip: !kRealFontsAvailable, (tester) async {
    tester.view.physicalSize = const Size(360, 1000);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    for (final MapEntry(key: id, value: question) in _pictured().entries) {
      final view = Scaffold(
        body: SafeArea(
          child: QuestionView(
            question: question,
            answered: false,
            selectedChoiceId: null,
            textController: TextEditingController(),
            onSelectChoice: (_) {},
          ),
        ),
      );
      for (final dark in [false, true]) {
        await _pump(tester, view, dark: dark);
        await _shoot(tester, 'image_$id${dark ? '_dark' : ''}');
        expect(tester.takeException(), isNull, reason: id);
        expect(find.byKey(const Key('image-missing')), findsNothing);
      }
    }
    // One picture full screen and with enlarged text is enough.
    final first = _pictured().values.firstOrNull?.stimulus;
    final part = first?.image != null
        ? first
        : first?.parts.where((p) => p.image != null).firstOrNull;
    if (part == null) return;
    await _pump(
      tester,
      ImageFullScreen(image: part.image!, title: part.title),
      dark: true,
    );
    await _shoot(tester, 'image_full_dark');
    await _pump(tester, ImageFullScreen(image: part.image!, title: part.title));
    await _shoot(tester, 'image_full');
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    await _pump(
      tester,
      Scaffold(
        body: ListView(
          padding: kPagePadding,
          children: [ImageCard(image: part.image!, title: part.title)],
        ),
      ),
    );
    await _shoot(tester, 'image_large_text');
    expect(tester.takeException(), isNull);
  });

  testWidgets('credits', skip: !kRealFontsAvailable, (tester) async {
    tester.view.physicalSize = const Size(360, 1400);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    for (final dark in [false, true]) {
      await _pump(tester, const CreditsScreen(), dark: dark);
      await _shoot(tester, 'credits${dark ? '_dark' : ''}');
    }
    await _pump(tester, const AboutScreen());
    await _shoot(tester, 'about');
    expect(tester.takeException(), isNull);
  });

  test('the bundle has the pictures it names', () async {
    TestWidgetsFlutterBinding.ensureInitialized();
    for (final id in _pictured().keys) {
      final data = await rootBundle.load('${SourceImage.folder}/$id.webp');
      expect(data.lengthInBytes, greaterThan(1000), reason: id);
    }
  });
}
