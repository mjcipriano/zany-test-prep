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
import 'package:zany_test_prep/domain/models/profile.dart';

import '../helpers/fonts.dart';

// Phone previews (360x780 logical, 3x) of AP English Language: the home path
// and the first questions of its practice test, which show a nonfiction
// passage or a student's draft above each question. Written to build/previews/.
//
//   flutter test --tags screenshots test/screenshots/aplang_preview_test.dart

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
    'assets/content/aplang.bundle.json',
  ).readAsStringSync();
  setUpAll(() => loadRealFonts(emoji: true));

  testWidgets('AP English Language previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);

    final store = MemoryStore();
    store.setString('onboarded.v1', 'true');
    store.setString(
      'profile.v1',
      jsonEncode(UserProfile.initial('aplang', 15).toJson()),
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
    await _shoot(tester, 'aplang_home');

    // Home -> Practice Test: 45 questions, most of them on a passage or draft.
    await tester.scrollUntilVisible(
      find.text('Practice Test'),
      200,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.ensureVisible(find.text('Practice Test'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Practice Test'));
    await tester.pumpAndSettle();
    await _shoot(tester, 'aplang_test_intro');
    await tester.tap(find.text('Begin test'));
    await tester.pumpAndSettle();
    for (var i = 1; i <= 6; i++) {
      await _shoot(tester, 'aplang_test_q$i');
      await tester.tap(find.text('Skip'));
      await tester.pumpAndSettle();
    }
    expect(tester.takeException(), isNull);
  });
}
