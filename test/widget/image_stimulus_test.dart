import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/features/free_response/task_sources.dart';
import 'package:zany_test_prep/features/lessons/image_card.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/fonts.dart';

const _alt =
    'A drawing in black lines on a white page: a circle on a stick inside a '
    'frame, under the words A PAGE FROM AN OLD PAPER.';
const _credit = 'An invented page for the tests, 1900';

Map<String, dynamic> _image([String id = 'apush-test-page']) => {
  'type': 'image',
  'title': 'A page',
  'image': {'id': id, 'alt': _alt, 'credit': _credit},
};

/// The app's assets, with one picture added to them.
class _Bundle extends CachingAssetBundle {
  static final _page = File('test/fixtures/source_image.webp');

  @override
  Future<ByteData> load(String key) async =>
      key == 'assets/images/sources/apush-test-page.webp'
      ? ByteData.sublistView(_page.readAsBytesSync())
      : rootBundle.load(key);
}

Question _question(Map<String, dynamic> stimulus) => Question.fromJson({
  'question_id': 'q1',
  'exam_id': 'apush',
  'domain': 'd',
  'section': 's',
  'skill': 'k',
  'lesson_id': 'l',
  'difficulty': 'medium',
  'question_type': 'data_interpretation',
  'estimated_time_seconds': 60,
  'prompt': 'What does the page show?',
  'explanation': 'e',
  'stimulus': stimulus,
  'choices': [
    for (final id in ['A', 'B', 'C', 'D'])
      {'id': id, 'text': 'Option $id', 'rationale': 'r'},
  ],
  'correct_choice': 'B',
});

Future<void> _pump(
  WidgetTester tester,
  Widget body, {
  double textScale = 1,
  bool dark = false,
}) async {
  tester.view.physicalSize = const Size(360, 780);
  tester.view.devicePixelRatio = 1.0;
  tester.platformDispatcher.textScaleFactorTestValue = textScale;
  addTearDown(tester.view.reset);
  addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
  // Decoding a picture is real work outside the test's clock.
  await tester.runAsync(() async {
    await tester.pumpWidget(
      DefaultAssetBundle(
        bundle: _Bundle(),
        child: MaterialApp(
          theme: dark ? AppTheme.dark() : AppTheme.light(),
          home: Scaffold(body: body),
        ),
      ),
    );
    for (var i = 0; i < 20 && find.byType(RawImage).evaluate().isEmpty; i++) {
      await Future<void>.delayed(const Duration(milliseconds: 20));
      await tester.pump();
    }
    await Future<void>.delayed(const Duration(milliseconds: 50));
  });
  await tester.pumpAndSettle();
}

Widget _view(Map<String, dynamic> stimulus) => QuestionView(
  question: _question(stimulus),
  answered: false,
  selectedChoiceId: null,
  textController: TextEditingController(),
  onSelectChoice: (_) {},
);

void main() {
  setUpAll(() async {
    if (kRealFontsAvailable) await loadRealFonts();
  });

  test('an image stimulus carries its picture, description and credit', () {
    final s = Stimulus.fromJson(_image());
    expect(s.isImage, isTrue);
    expect(s.isLongPassage, isFalse);
    expect(s.title, 'A page');
    expect(s.image!.asset, 'assets/images/sources/apush-test-page.webp');
    expect(s.image!.alt, _alt);
    expect(s.image!.credit, _credit);
  });

  test('a stimulus that names no picture has none', () {
    expect(Stimulus.fromJson({'type': 'passage', 'text': 'x'}).image, isNull);
  });

  testWidgets('the picture fills the card, with its title and credit', (
    tester,
  ) async {
    await _pump(tester, _view(_image()));
    expect(find.text('A page'), findsOneWidget);
    expect(find.text(_credit), findsOneWidget);
    expect(find.byKey(const Key('image-missing')), findsNothing);
    final size = tester.getSize(find.byKey(const Key('source-image')));
    expect(size.width, greaterThan(290));
    expect(size.height / size.width, closeTo(420 / 600, 0.01));
    expect(tester.takeException(), isNull);
  });

  testWidgets('a screen reader hears the description and can open it', (
    tester,
  ) async {
    final handle = tester.ensureSemantics();
    await _pump(tester, _view(_image()));
    expect(
      tester.getSemantics(find.byType(SourcePicture)),
      matchesSemantics(
        label: _alt,
        isImage: true,
        isButton: true,
        hasTapAction: true,
        onTapHint: 'see it full screen',
      ),
    );
    handle.dispose();
  });

  for (final dark in [false, true]) {
    testWidgets('a tap opens it full screen${dark ? ' (dark)' : ''}, and the '
        'button closes it', (tester) async {
      await _pump(tester, _view(_image()), dark: dark);
      await tester.tap(find.byType(SourcePicture));
      await tester.pumpAndSettle();
      expect(find.byType(ImageFullScreen), findsOneWidget);
      expect(find.byKey(const Key('image-zoom')), findsOneWidget);
      expect(
        tester.widget<Image>(find.byKey(const Key('source-image')).last).color,
        dark ? isNotNull : isNull,
      );
      expect(find.textContaining(_credit), findsWidgets);
      await tester.tap(find.byKey(const Key('image-close')));
      await tester.pumpAndSettle();
      expect(find.byType(ImageFullScreen), findsNothing);
      await tester.tap(find.byTooltip('See the picture full screen'));
      await tester.pumpAndSettle();
      expect(find.byType(ImageFullScreen), findsOneWidget);
    });
  }

  testWidgets('a missing file shows the description, not an error', (
    tester,
  ) async {
    await _pump(tester, _view(_image('apush-not-there')));
    expect(tester.takeException(), isNull);
    expect(find.byKey(const Key('image-missing')), findsOneWidget);
    expect(find.text(_alt), findsOneWidget);
    expect(find.text('What does the page show?'), findsOneWidget);
    await tester.tap(find.byType(SourcePicture));
    await tester.pumpAndSettle();
    expect(find.text(_alt), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('a picture stands beside a text in a set', (tester) async {
    await _pump(
      tester,
      _view({
        'type': 'set',
        'title': 'Two sources',
        'parts': [
          {'type': 'passage', 'title': 'Source 1', 'text': 'A text.'},
          {..._image(), 'title': 'Source 2'},
        ],
      }),
    );
    expect(find.text('A text.'), findsOneWidget);
    expect(find.text('Source 2'), findsOneWidget);
    expect(find.byType(ImageCard), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('in a long list of sources it opens under its title', (
    tester,
  ) async {
    final stimulus = Stimulus.fromJson({
      'type': 'set',
      'title': 'Documents',
      'parts': [
        for (var i = 1; i < 4; i++)
          {'type': 'passage', 'title': 'Document $i', 'text': 'Text $i.'},
        {..._image(), 'title': 'Document 4'},
      ],
    });
    await _pump(
      tester,
      SingleChildScrollView(
        child: TaskSources(stimulus: stimulus, open: <int>{}),
      ),
    );
    expect(find.text(_credit), findsOneWidget, reason: 'the preview line');
    await tester.tap(find.text('Document 4'));
    await tester.pumpAndSettle();
    expect(find.byType(ImageCard), findsOneWidget);
    expect(find.text('Document 4'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('twice the text size lays out without overflow', (tester) async {
    await _pump(tester, _view(_image()), textScale: 2);
    expect(tester.takeException(), isNull);
    await tester.tap(find.byType(SourcePicture));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);
    expect(
      tester.getSize(find.byKey(const Key('image-zoom'))).height,
      greaterThan(300),
      reason: 'the credit line must not crowd out the picture',
    );
  }, skip: !kRealFontsAvailable);
}
