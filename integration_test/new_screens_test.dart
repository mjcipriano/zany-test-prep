import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:zany_test_prep/app/app.dart';
import 'package:zany_test_prep/core/sound_service.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/lessons/figure_view.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../test/fixtures/figures_demo.dart';
import '../test/helpers/device_flows.dart' show waitFor;

/// On-device smoke test for the screens added with the graph, table, program
/// and two-answer questions. It runs on an Android emulator (the "Device smoke
/// test" workflow) with the real engine, the real asset bundle and the device's
/// own fonts, which the headless widget tests do not have. It also draws one
/// figure of every type (graphs and diagrams) in both themes.
///
/// Run with: flutter test integration_test/new_screens_test.dart
void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  setUp(() => SharedPreferences.setMockInitialValues({}));

  Future<ContentBundle> load(String exam) async => ContentBundle.fromJson(
    jsonDecode(await rootBundle.loadString('assets/content/$exam.bundle.json'))
        as Map<String, dynamic>,
  );

  Future<void> show(WidgetTester tester, Question question) async {
    await tester.pumpWidget(
      MaterialApp(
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
    );
    await tester.pump(const Duration(milliseconds: 300));
    expect(tester.takeException(), isNull, reason: question.id);
  }

  testWidgets('the app starts on a device', (tester) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [soundServiceProvider.overrideWithValue(NoopSoundService())],
        child: const ZanyTestPrepApp(),
      ),
    );
    // The SAT loads in another isolate; the splash shows until it is there.
    await waitFor(tester, find.text('Welcome to Zany Test Prep'));
    expect(tester.takeException(), isNull);
    expect(find.byType(MaterialApp), findsOneWidget);
    expect(find.text('Welcome to Zany Test Prep'), findsOneWidget);
  });

  testWidgets('graphs, tables, programs and pairings draw on a device', (
    tester,
  ) async {
    final micro = await load('apmicro');
    final macro = await load('apmacro');
    final enviro = await load('apes');
    final csp = await load('apcsp');

    bool isGraph(Question q) => q.stimulus?.figure?['kind'] == 'graph';
    for (final q in [
      ...micro.questions.where(isGraph).take(6),
      ...macro.questions.where(isGraph).take(6),
      ...enviro.questions.where(isGraph).take(3),
    ]) {
      await show(tester, q);
      expect(find.byType(FigureView), findsOneWidget);
    }

    for (final q
        in enviro.questions
            .where((q) => q.stimulus?.isTable ?? false)
            .take(4)) {
      await show(tester, q);
      expect(find.byType(DataTable), findsOneWidget);
      expect(find.byType(SideScroll), findsOneWidget);
    }

    final programs = csp.questions.where((q) => q.stimulus?.isCode ?? false);
    for (final q in [
      ...programs.take(3),
      ...programs.where((q) => q.stimulus?.title == 'Grid and program').take(3),
    ]) {
      await show(tester, q);
      expect(find.byType(CodeCard), findsOneWidget);
    }

    for (final q
        in csp.questions.where((q) => q.tags.contains('select-two')).take(3)) {
      await show(tester, q);
      expect(find.textContaining(' and '), findsWidgets);
    }
  });

  testWidgets('ACT science sets and essays draw on a device', (tester) async {
    final act = await load('act');
    final sets = act.questions.where((q) => q.stimulus?.isSet ?? false);
    final essays = act.questions.where((q) => askedMarker(q.prompt) != null);
    expect(sets, isNotEmpty);
    expect(essays, isNotEmpty);
    for (final q in [...sets.take(6), ...essays.take(6)]) {
      await show(tester, q);
      expect(find.byType(QuestionView), findsOneWidget);
    }
  });

  testWidgets('graphs and diagrams of every type draw on a device', (
    tester,
  ) async {
    // one of each: curves, shaded regions, bars, box plots, circuits, food
    // webs, trees, pedigrees... (tools/make_figures_demo.py builds them)
    final figures = (jsonDecode(figuresDemoJson) as Map)
        .cast<String, dynamic>();
    expect(figures.length, greaterThan(30));
    for (final dark in [false, true]) {
      for (final entry in figures.entries) {
        final figure = (entry.value as Map).cast<String, dynamic>();
        await tester.pumpWidget(
          MaterialApp(
            theme: dark ? AppTheme.dark() : AppTheme.light(),
            home: Scaffold(
              body: SafeArea(
                child: ListView(
                  padding: kPagePadding,
                  children: [FigureView(figure: figure)],
                ),
              ),
            ),
          ),
        );
        await tester.pump(const Duration(milliseconds: 100));
        expect(tester.takeException(), isNull, reason: entry.key);
        expect(find.byType(FigureView), findsOneWidget);
        expect(
          find.bySemanticsLabel(figure['alt'] as String),
          findsOneWidget,
          reason: entry.key,
        );
      }
    }
  });
}
