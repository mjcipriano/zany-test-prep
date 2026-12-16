import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/features/lessons/figure_view.dart';

import '../helpers/adaptive_fixtures.dart';

Future<void> _pump(WidgetTester tester, Map<String, dynamic> figure) async {
  tester.view.physicalSize = const Size(360, 780);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.reset);
  await tester.pumpWidget(
    MaterialApp(
      home: Scaffold(
        body: SingleChildScrollView(child: FigureView(figure: figure)),
      ),
    ),
  );
  await tester.pump();
}

void main() {
  testWidgets('a graph draws its lines, marks and labels without error', (
    tester,
  ) async {
    await _pump(tester, {
      'kind': 'graph',
      'caption': 'Supply and demand in one market',
      'alt':
          'D runs from (0, 14) to (100, 4). S runs from (0, 6) to (100, 16).',
      'x_label': 'Quantity (units)',
      'y_label': 'Price (\$)',
      'x_max': 100,
      'y_max': 20,
      'x_ticks': [0, 20, 40, 60, 80, 100],
      'y_ticks': [0, 4, 8, 12, 16, 20],
      'lines': [
        {
          'label': 'D',
          'points': [
            [0, 14],
            [100, 4],
          ],
        },
        {
          'label': 'S',
          'points': [
            [0, 6],
            [100, 16],
          ],
          'dashed': true,
        },
      ],
      'points': [
        {'x': 40, 'y': 10, 'label': 'E'},
      ],
      'guides': [
        {'x': 40, 'y': 10},
      ],
      'hlines': [
        {'y': 8, 'label': 'Ceiling'},
      ],
      'vlines': [
        {'x': 60, 'label': 'LRAS'},
      ],
    });
    expect(tester.takeException(), isNull);
    expect(find.text('Supply and demand in one market'), findsOneWidget);
    // the description of the lines is there for screen readers
    expect(find.bySemanticsLabel(RegExp('D runs from')), findsOneWidget);
  });

  test('economics and environmental science bundles carry graphs', () {
    for (final (exam, least) in [
      ('apmicro', 90),
      ('apmacro', 90),
      ('apes', 30),
    ]) {
      final graphs = realBundle(
        exam,
      ).questions.where((q) => q.stimulus?.figure?['kind'] == 'graph');
      expect(graphs.length, greaterThan(least), reason: exam);
      for (final q in graphs) {
        final figure = q.stimulus!.figure!;
        expect(figure['alt'], isNotEmpty);
        expect(figure['lines'], isNotEmpty);
      }
    }
  });
}
