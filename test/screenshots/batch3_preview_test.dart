@Tags(['screenshots'])
library;

import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/app.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/core/sound_service.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/avatar_repository.dart';
import 'package:zany_test_prep/data/repositories/content_repository.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/profile.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/fonts.dart';

// Phone previews (360x780 logical, 3x) of the third group of exams: the AP
// English Literature home path and practice test (a poem or a passage above
// each question), and three AP Computer Science Principles programs, which
// are shown in a fixed-width font. Written to build/previews/.
//
//   flutter test --tags screenshots test/screenshots/batch3_preview_test.dart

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

void main() {
  final bundleJson = File(
    'assets/content/aplit.bundle.json',
  ).readAsStringSync();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('AP English Literature previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    final store = MemoryStore();
    store.setString('onboarded.v1', 'true');
    store.setString(
      'profile.v1',
      jsonEncode(UserProfile.initial('aplit', 15).toJson()),
    );
    final examsJson = File('assets/content/exams.json').readAsStringSync();
    final catalogJson = File(
      'assets/avatar/manifest/avatar_catalog.json',
    ).readAsStringSync();
    await tester.pumpWidget(
      RepaintBoundary(
        key: _boundaryKey,
        child: ProviderScope(
          overrides: [
            contentRepositoryProvider.overrideWithValue(
              ContentRepository(
                reader: (path) async =>
                    path.endsWith('exams.json') ? examsJson : bundleJson,
              ),
            ),
            avatarRepositoryProvider.overrideWithValue(
              AvatarRepository(reader: (path) async => catalogJson),
            ),
            keyValueStoreProvider.overrideWith((ref) async => store),
            soundServiceProvider.overrideWithValue(NoopSoundService()),
          ],
          child: const ZanyTestPrepApp(),
        ),
      ),
    );
    await tester.pump();
    await tester.pumpAndSettle();
    await _shoot(tester, 'aplit_home');

    await tester.scrollUntilVisible(
      find.text('Practice Test'),
      200,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.ensureVisible(find.text('Practice Test'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Practice Test'));
    await tester.pumpAndSettle();
    await _shoot(tester, 'aplit_test_intro');
    await tester.tap(find.text('Begin test'));
    await tester.pumpAndSettle();
    // one question from each of the first two texts
    for (var i = 1; i <= 13; i++) {
      if (i == 1 || i == 13) await _shoot(tester, 'aplit_test_q$i');
      await tester.tap(find.text('Skip'));
      await tester.pumpAndSettle();
    }
    expect(tester.takeException(), isNull);
  });

  testWidgets('AP CSP program previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    final bundle = ContentBundle.fromJson(
      jsonDecode(File('assets/content/apcsp.bundle.json').readAsStringSync())
          as Map<String, dynamic>,
    );
    final programs = [
      for (final q in bundle.questions)
        if (q.stimulus?.isCode ?? false) q,
    ]..sort((a, b) => b.stimulus!.text!.length - a.stimulus!.text!.length);
    // the longest listing, one from the middle and a short one
    final picks = [
      programs.first,
      programs[programs.length ~/ 2],
      programs.last,
    ];
    for (final (i, q) in picks.indexed) {
      await tester.pumpWidget(
        RepaintBoundary(
          key: _boundaryKey,
          child: MaterialApp(
            theme: AppTheme.light(),
            home: Scaffold(
              body: SafeArea(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: QuestionView(
                    question: q,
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
      await _shoot(tester, 'apcsp_program_${i + 1}');
    }
    expect(tester.takeException(), isNull);
  });
}
