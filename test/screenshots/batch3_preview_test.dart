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
import 'package:zany_test_prep/domain/models/question.dart';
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

  testWidgets('program, graph and table previews', skip: !kRealFontsAvailable, (
    tester,
  ) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.reset);
    ContentBundle load(String exam) => ContentBundle.fromJson(
      jsonDecode(File('assets/content/$exam.bundle.json').readAsStringSync())
          as Map<String, dynamic>,
    );
    final csp = load('apcsp');
    final micro = load('apmicro');
    final macro = load('apmacro');
    final enviro = load('apes');
    bool lines(Question q, int n) =>
        (q.stimulus?.figure?['lines'] as List?)?.length == n;
    final picks = <String, Question>{
      // a robot program, the longest listing, and a two-answer question
      'apcsp_robot': csp.questions.firstWhere(
        (q) => q.stimulus?.title == 'Grid and program' && q.id.contains('hard'),
      ),
      'apcsp_program':
          (csp.questions.where((q) => q.stimulus?.isCode ?? false).toList()
                ..sort(
                  (a, b) => b.stimulus!.text!.length - a.stimulus!.text!.length,
                ))
              .first,
      'apcsp_two_answers': csp.questions.firstWhere(
        (q) => q.tags.contains('select-two'),
      ),
      // graphs: four lines, a monopoly, AD-AS with LRAS, a growth curve
      'apmicro_shift': micro.questions.firstWhere((q) => lines(q, 4)),
      'apmicro_monopoly': micro.questions.firstWhere(
        (q) =>
            q.stimulus?.figure?['caption'].toString().contains('monopolist') ??
            false,
      ),
      'apmicro_ppc': micro.questions.firstWhere(
        (q) => q.stimulus?.figure?['points'] != null,
      ),
      'apmacro_adas': macro.questions.firstWhere(
        (q) => q.stimulus?.figure?['vlines'] != null,
      ),
      'apmacro_money': macro.questions.firstWhere(
        (q) =>
            q.stimulus?.figure?['caption'] == 'The money market' && lines(q, 3),
      ),
      'apes_population': enviro.questions.firstWhere(
        (q) => q.stimulus?.figure?['x_label'] == 'Years since the first count',
      ),
      'apes_table': enviro.questions.firstWhere(
        (q) => q.stimulus?.isTable ?? false,
      ),
    };
    for (final entry in picks.entries) {
      await tester.pumpWidget(
        RepaintBoundary(
          key: _boundaryKey,
          child: MaterialApp(
            debugShowCheckedModeBanner: false,
            theme: AppTheme.light(),
            home: Scaffold(
              body: SafeArea(
                child: QuestionView(
                  question: entry.value,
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
      await _shoot(tester, entry.key);
      expect(tester.takeException(), isNull, reason: entry.key);
    }
  });
}
