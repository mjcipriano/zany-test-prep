import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/features/lessons/figure_view.dart';
import 'package:zany_test_prep/features/lessons/figures/figure_ink.dart';

// The graph and diagram figures: every kind and feature is pumped on a phone
// 360 logical pixels wide, in the light and the dark theme. The figures come
// from test/fixtures/figures_demo.json (written by tools/make_figures_demo.py
// with the same builders course content uses) and from specs written here
// for the corners the fixture does not reach.

Future<void> _pump(
  WidgetTester tester,
  Map<String, dynamic> figure, {
  bool dark = false,
}) async {
  tester.view.physicalSize = const Size(360, 780);
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.reset);
  await tester.pumpWidget(
    MaterialApp(
      theme: dark ? AppTheme.dark() : AppTheme.light(),
      home: Scaffold(
        body: ListView(
          padding: kPagePadding,
          children: [FigureView(figure: figure)],
        ),
      ),
    ),
  );
  await tester.pump();
}

final _canvas = find.byKey(const ValueKey('figure-canvas'));

Map<String, dynamic> _graph(Map<String, dynamic> more) => {
  'kind': 'graph',
  'alt': 'A test graph with its own description.',
  'x_label': 'x',
  'y_label': 'y',
  'x_min': -4,
  'x_max': 4,
  'y_min': -2,
  'y_max': 6,
  'x_ticks': [-4, -2, 0, 2, 4],
  'y_ticks': [-2, 0, 2, 4, 6],
  ...more,
};

Map<String, dynamic> _diagram(List<Map<String, dynamic>> elements) => {
  'kind': 'diagram',
  'alt': 'A test diagram with its own description.',
  'width': 300,
  'height': 200,
  'elements': elements,
};

void main() {
  final demo =
      (jsonDecode(File('test/fixtures/figures_demo.json').readAsStringSync())
              as Map)
          .cast<String, dynamic>();

  group('every demonstration figure', () {
    for (final entry in demo.entries) {
      final figure = (entry.value as Map).cast<String, dynamic>();
      for (final dark in [false, true]) {
        testWidgets('${entry.key} draws in ${dark ? 'dark' : 'light'}', (
          tester,
        ) async {
          await _pump(tester, figure, dark: dark);
          expect(tester.takeException(), isNull);
          // the description is what a screen reader says
          expect(
            find.bySemanticsLabel(figure['alt'] as String),
            findsOneWidget,
          );
          // it fits the card on a 360-pixel phone and has a sensible height
          final size = tester.getSize(_canvas);
          expect(size.width, lessThanOrEqualTo(288));
          expect(size.height, inInclusiveRange(60, 520));
          if (figure['caption'] != null) {
            expect(find.text(figure['caption'] as String), findsOneWidget);
          }
        });
      }
    }

    test('the fixture holds every kind of figure the task lists', () {
      for (final name in [
        'curve_area',
        'piecewise',
        'cost_curves',
        'histogram',
        'grouped_bars',
        'boxplots',
        'dot_plot',
        'free_body',
        'circuit',
        'food_web',
        'cycle',
        'soil',
        'atmosphere',
        'pyramid',
        'cladogram',
        'probability_tree',
        'pedigree',
        'venn',
        'network',
        'flowchart',
        'rings',
        'sectors',
        'particles',
      ]) {
        expect(demo.keys, contains(name));
      }
      final types = <String>{
        for (final f in demo.values)
          if ((f as Map)['kind'] == 'diagram')
            for (final e in f['elements'] as List) (e as Map)['type'] as String,
      };
      expect(
        types,
        containsAll([
          'rect',
          'circle',
          'ellipse',
          'polygon',
          'line',
          'polyline',
          'arrow',
          'arc',
          'wedge',
          'text',
          'band',
          'dots',
          'resistor',
          'battery',
          'capacitor',
          'switch',
          'bulb',
          'ammeter',
          'voltmeter',
          'force',
          'male',
          'female',
        ]),
      );
    });
  });

  group('graph features', () {
    final specs = <String, Map<String, dynamic>>{
      'a smoothed curve from sparse points': _graph({
        'lines': [
          {
            'label': 'f',
            'curve': true,
            'points': [
              [-4, 5],
              [-2, 1],
              [0, 0],
              [2, 1],
              [4, 5],
            ],
          },
        ],
      }),
      'a curve that doubles back': _graph({
        'lines': [
          {
            'label': 'S',
            'curve': true,
            'points': [
              [0, -2],
              [3, 1],
              [1, 4],
              [-1, 6],
            ],
          },
        ],
      }),
      'segments, arrows, markers and every dash style': _graph({
        'lines': [
          {
            'label': 'a',
            'segments': [
              [
                [-4, -1],
                [-1, 2],
              ],
              [
                [1, 2],
                [4, 5],
              ],
            ],
            'arrows': 'both',
          },
          {
            'label': 'b',
            'style': 'dotted',
            'markers': true,
            'points': [
              [-4, 4],
              [0, 3],
              [4, 1],
            ],
            'arrows': 'end',
            'label_at': 'start',
          },
          {
            'label': 'c',
            'style': 'dashdot',
            'markers': 'diamond',
            'color': 'rose',
            'points': [
              [-4, 0],
              [4, 0],
            ],
            'label_at': [2, 0.6],
          },
          {
            'label': 'd',
            'style': 'long',
            'markers': 'triangle',
            'points': [
              [-3, 6],
              [3, -2],
            ],
            'arrows': 'start',
            'label_at': 'none',
          },
          {
            'label': 'e',
            'dashed': true,
            'markers': 'square',
            'points': [
              [-4, -2],
              [4, 6],
            ],
          },
        ],
      }),
      'custom tick text, no grid': _graph({
        'grid': false,
        'x_ticks': [
          {'value': -3.14, 'label': '−π'},
          0,
          {'value': 3.14, 'label': 'π'},
        ],
        'y_ticks': ['-2', 0, 2.5],
        'lines': [
          {
            'label': '',
            'points': [
              [-4, 0],
              [4, 2],
            ],
          },
        ],
      }),
      'open and closed points with fixed and free labels': _graph({
        'points': [
          {'x': -1, 'y': 2, 'open': true},
          {'x': -1, 'y': 4, 'label': 'A'},
          {'x': 4, 'y': 6, 'label': 'corner'},
          {'x': -4, 'y': -2, 'label': 'B', 'label_pos': 'ne'},
          for (final pos in ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw'])
            {'x': 1, 'y': 1, 'label': pos, 'label_pos': pos, 'color': 'teal'},
        ],
      }),
      'regions under, between and as a polygon': _graph({
        'lines': [
          {
            'label': 'f',
            'curve': true,
            'points': [
              [-4, 1],
              [0, 5],
              [4, 2],
            ],
          },
          {
            'label': 'g',
            'points': [
              [-4, 0],
              [4, 1],
            ],
          },
        ],
        'regions': [
          {'kind': 'under', 'line': 'f', 'from': -3, 'to': -1, 'label': 'A'},
          {'kind': 'under', 'line': 0, 'from': 1, 'to': 2, 'base': -1},
          {
            'kind': 'between',
            'lines': ['f', 'g'],
            'from': -1,
            'to': 1,
            'label': 'B',
            'hatch': true,
            'color': 'amber',
          },
          {
            'kind': 'polygon',
            'points': [
              [2, -2],
              [4, -2],
              [4, 0],
            ],
            'label': 'C',
            'label_at': [3.5, -1.5],
          },
          // a region that names a line that is not there draws nothing
          {'kind': 'under', 'line': 'missing', 'from': 0, 'to': 1},
        ],
        'notes': [
          {'x': 0, 'y': -1, 'text': 'a note'},
          {'x': 2, 'y': 3, 'text': 'bold', 'bold': true},
        ],
      }),
      'a legend that wraps': _graph({
        'legend': true,
        'lines': [
          for (final (i, name) in [
            'Median household income',
            'Rent',
            'Food',
            'Transport and fuel',
            'Other',
          ].indexed)
            {
              'label': name,
              'markers': i.isEven,
              'points': [
                [-4, i],
                [4, i + 1],
              ],
            },
        ],
      }),
      'a histogram': _graph({
        'x_min': 0,
        'x_max': 50,
        'y_min': 0,
        'y_max': 8,
        'x_ticks': [0, 10, 20, 30, 40, 50],
        'y_ticks': [0, 2, 4, 6, 8],
        'histogram': {
          'edges': [0, 10, 20, 30, 40, 50],
          'counts': [1, 0, 8, 5, 2],
        },
      }),
      'bars with long names, negatives and values': {
        'kind': 'graph',
        'alt': 'A bar chart used in a test, with five bars.',
        'y_label': 'Change (%)',
        'x_label': 'Region',
        'y_min': -10,
        'y_max': 20,
        'y_ticks': [-10, 0, 10, 20],
        'bars': {
          'categories': [
            'North and North-East',
            'South',
            'Extraordinarily long name',
            'W',
            'Centre',
          ],
          'series': [
            {
              'label': '',
              'values': [12, -6, 0, 20, null],
            },
          ],
          'show_values': true,
        },
      },
      'four grouped series': {
        'kind': 'graph',
        'alt': 'A grouped bar chart used in a test, four series.',
        'y_max': 10,
        'y_ticks': [0, 5, 10],
        'bars': {
          'categories': ['A', 'B'],
          'series': [
            for (final s in ['one', 'two', 'three', 'four'])
              {
                'label': s,
                'values': [3, 7],
              },
          ],
        },
      },
      'a dot plot': {
        'kind': 'graph',
        'alt': 'A dot plot used in a test, with a tall stack.',
        'x_label': 'Value',
        'x_min': 0,
        'x_max': 5,
        'x_ticks': [0, 1, 2, 3, 4, 5],
        'dots': {
          'values': [
            [0, 1],
            [1, 12],
            [2.5, 3],
            [5, 2],
          ],
        },
      },
      'box plots with outliers': {
        'kind': 'graph',
        'alt': 'Two box plots used in a test, one with outliers.',
        'x_label': 'Value',
        'x_min': 0,
        'x_max': 100,
        'x_ticks': [0, 25, 50, 75, 100],
        'boxes': [
          {
            'label': 'First',
            'min': 10,
            'q1': 20,
            'median': 30,
            'q3': 50,
            'max': 70,
            'outliers': [95, 100],
          },
          {'min': 0, 'q1': 0, 'median': 50, 'q3': 100, 'max': 100},
        ],
      },
    };
    specs.forEach((name, spec) {
      for (final dark in [false, true]) {
        testWidgets('$name (${dark ? 'dark' : 'light'})', (tester) async {
          await _pump(tester, spec, dark: dark);
          expect(tester.takeException(), isNull);
          expect(find.bySemanticsLabel(spec['alt'] as String), findsOneWidget);
          expect(tester.getSize(_canvas).width, lessThanOrEqualTo(288));
        });
      }
    });

    testWidgets('a legend and a second line of bar names add height', (
      tester,
    ) async {
      await _pump(tester, _graph({'lines': const []}));
      final plain = tester.getSize(_canvas).height;
      await _pump(tester, specs['a legend that wraps']!);
      expect(tester.getSize(_canvas).height, greaterThan(plain + 30));
      await _pump(tester, specs['bars with long names, negatives and values']!);
      expect(tester.getSize(_canvas).height, greaterThan(plain));
    });

    testWidgets('a graph with only the original keys keeps its size', (
      tester,
    ) async {
      await _pump(tester, demo['classic'] as Map<String, dynamic>);
      expect(tester.takeException(), isNull);
      expect(tester.getSize(_canvas), const Size(288, 236));
    });

    testWidgets('dashed reference lines and guides are stroked', (
      tester,
    ) async {
      // They were lost once: a dash drawn as a path needs a stroking paint,
      // and a test that only looks for exceptions does not see a blank.
      await _pump(tester, demo['classic'] as Map<String, dynamic>);
      var dashes = 0;
      expect(
        tester.renderObject(
          find.descendant(of: _canvas, matching: find.byType(CustomPaint)),
        ),
        paints..everything((method, arguments) {
          if (method == #drawPath) {
            final paint = arguments[1] as Paint;
            // a Paint keeps its width as a 32-bit float
            if ((paint.strokeWidth - 1.2).abs() < 0.001) {
              expect(paint.style, PaintingStyle.stroke);
              dashes++;
            }
          }
          return true;
        }),
      );
      // one price line, one quantity line and two drops from the point
      expect(dashes, greaterThan(40));
    });

    testWidgets('broken graph data draws what it can and never throws', (
      tester,
    ) async {
      for (final spec in <Map<String, dynamic>>[
        {'kind': 'graph'},
        {'kind': 'graph', 'x_max': 0, 'y_max': -3, 'x_ticks': 'none'},
        _graph({
          'lines': [
            {
              'label': 'one point',
              'points': [
                [1, 1],
              ],
            },
            {'label': 'no points'},
            {'label': 'bad', 'points': 'x', 'curve': true},
            {
              'segments': [
                [],
                [
                  [0, 0],
                  [0, 0],
                  [0, 0],
                ],
              ],
              'curve': true,
              'arrows': 'both',
            },
          ],
          'points': [<String, dynamic>{}],
          'regions': [
            <String, dynamic>{},
            {
              'kind': 'between',
              'lines': [0],
            },
            {
              'kind': 'polygon',
              'points': [
                [1, 1],
              ],
            },
          ],
          'hlines': [<String, dynamic>{}],
          'vlines': [<String, dynamic>{}],
          'guides': [<String, dynamic>{}],
          'notes': [<String, dynamic>{}],
          'histogram': {
            'edges': [1],
            'counts': [3, 4],
          },
        }),
        {'kind': 'graph', 'bars': <String, dynamic>{}},
        {
          'kind': 'graph',
          'bars': {
            'categories': ['a'],
            'series': [<String, dynamic>{}],
          },
        },
        {'kind': 'graph', 'dots': <String, dynamic>{}},
        {
          'kind': 'graph',
          'boxes': [<String, dynamic>{}],
        },
      ]) {
        await _pump(tester, spec);
        expect(tester.takeException(), isNull, reason: '$spec');
      }
    });
  });

  group('diagram elements', () {
    testWidgets('every element with every option draws in both themes', (
      tester,
    ) async {
      final spec = _diagram([
        for (final fill in ['ink', 'accent', 'amber', 'teal', 'rose', 'muted'])
          {
            'type': 'rect',
            'x': 10,
            'y': 10,
            'w': 80,
            'h': 30,
            'r': 6,
            'fill': fill,
            'solid': fill == 'ink',
            'label': 'A label that is much too long for its box',
          },
        {'type': 'rect', 'x': 0, 'y': 0, 'w': 300, 'h': 200, 'stroke': 'none'},
        {'type': 'circle', 'cx': 50, 'cy': 80, 'r': 20, 'dashed': true},
        {
          'type': 'ellipse',
          'cx': 120,
          'cy': 80,
          'rx': 30,
          'ry': 12,
          'label': 'e',
        },
        {
          'type': 'polygon',
          'points': [
            [160, 60],
            [200, 60],
            [180, 100],
          ],
          'label': 'p',
          'label_at': [180, 70],
          'label_width': 30,
          'size': 'xs',
        },
        {
          'type': 'line',
          'from': [0, 0],
          'to': [300, 200],
          'stroke': 'muted',
        },
        {
          'type': 'polyline',
          'points': [
            [0, 100],
            [50, 120],
            [100, 100],
          ],
          'smooth': true,
          'dashed': true,
        },
        for (final heads in ['end', 'start', 'both', 'none'])
          {
            'type': 'arrow',
            'from': [20, 120],
            'to': [140, 150],
            'heads': heads,
            'bend': heads == 'both' ? -12 : 0,
            'label': heads,
            'label_t': 0.3,
            'label_offset': [0, -6],
            'label_width': 40,
          },
        {
          'type': 'arrow',
          'from': [200, 120],
          'to': [280, 180],
          'via': [
            [240, 120],
            [240, 180],
          ],
          'heads': 'both',
          'label': 'elbow',
          'dashed': true,
          'stroke': 'rose',
        },
        {
          'type': 'arc',
          'cx': 250,
          'cy': 50,
          'r': 20,
          'start': 30,
          'sweep': -200,
          'heads': 'both',
          'label': 'θ',
        },
        {
          'type': 'wedge',
          'cx': 250,
          'cy': 50,
          'r': 30,
          'r_inner': 14,
          'start': 0,
          'sweep': 80,
          'fill': 'teal',
          'label': '1',
        },
        {
          'type': 'wedge',
          'cx': 250,
          'cy': 50,
          'r': 10,
          'start': 0,
          'sweep': 360,
        },
        {
          'type': 'wedge',
          'cx': 250,
          'cy': 50,
          'r': 12,
          'r_inner': 6,
          'start': 0,
          'sweep': 360,
          'fill': 'amber',
        },
        for (final anchor in ['start', 'middle', 'end'])
          {
            'type': 'text',
            'x': 150,
            'y': 170,
            'text': 'anchored $anchor\nsecond line',
            'anchor': anchor,
            'size': 'l',
            'halo': true,
            'max_width': 80,
            'color': 'accent',
            'weight': 'normal',
          },
        {'type': 'band', 'y': 180, 'h': 20, 'label': 'band', 'note': 'note'},
        {'type': 'band', 'y': 160, 'h': 20, 'x': 20, 'w': 100, 'fill': 'rose'},
        for (final shape in ['circle', 'square'])
          for (final hollow in [false, true])
            {
              'type': 'dots',
              'points': [
                [30, 30],
                [40, 34],
              ],
              'r': 4,
              'fill': 'amber',
              'hollow': hollow,
              'shape': shape,
            },
        for (final type in [
          'resistor',
          'battery',
          'capacitor',
          'switch',
          'bulb',
          'ammeter',
          'voltmeter',
        ])
          for (final to in [
            [80, 60],
            [20, 120],
            [20, 10],
          ])
            {
              'type': type,
              'from': [20, 60],
              'to': to,
              'label': 'X',
              'label_side': to[0] == 80 ? -1 : 1,
              'closed': to[1] == 120,
              'stroke': to[1] == 10 ? 'none' : 'ink',
            },
        {
          'type': 'force',
          'from': [150, 100],
          'angle': 225,
          'length': 40,
          'label': 'F',
        },
        {
          'type': 'force',
          'from': [150, 100],
          'to': [190, 60],
          'dashed': true,
        },
        for (final type in ['male', 'female'])
          for (final state in ['filled', 'half', 'plain'])
            {
              'type': type,
              'x': 260,
              'y': 150,
              'size': 16,
              'filled': state == 'filled',
              'half': state == 'half',
              'label': '1',
            },
      ]);
      for (final dark in [false, true]) {
        await _pump(tester, spec, dark: dark);
        expect(tester.takeException(), isNull);
        expect(find.bySemanticsLabel(spec['alt'] as String), findsOneWidget);
        expect(tester.getSize(_canvas), const Size(288, 192));
      }
    });

    testWidgets('unknown and broken elements are skipped without error', (
      tester,
    ) async {
      for (final spec in <Map<String, dynamic>>[
        {'kind': 'diagram'},
        {'kind': 'diagram', 'width': 0, 'height': -5, 'elements': 'none'},
        _diagram([
          {'type': 'hologram'},
          <String, dynamic>{},
          {'type': 'rect'},
          {
            'type': 'polygon',
            'points': [
              [1, 1],
            ],
            'label': 'x',
          },
          {'type': 'polyline', 'points': const []},
          {'type': 'arrow', 'label': 'nowhere'},
          {
            'type': 'arrow',
            'from': [5, 5],
            'to': [5, 5],
            'bend': 4,
            'heads': 'both',
          },
          {'type': 'arc'},
          {'type': 'wedge', 'label': 'w'},
          {'type': 'text'},
          {'type': 'band'},
          {'type': 'dots'},
          {'type': 'resistor'},
          {'type': 'force'},
          {'type': 'male'},
          {'type': 'line', 'stroke': 'no-such-colour'},
          {'type': 'rect', 'x': 1, 'y': 1, 'w': 9, 'h': 9, 'fill': '#ff0000'},
        ]),
      ]) {
        await _pump(tester, spec);
        expect(tester.takeException(), isNull, reason: '$spec');
      }
    });

    testWidgets('a diagram scales to the width it is given', (tester) async {
      final spec = _diagram([
        {'type': 'rect', 'x': 0, 'y': 0, 'w': 300, 'h': 200},
      ]);
      tester.view.physicalSize = const Size(600, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.reset);
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: Center(child: FigureView(figure: spec)),
          ),
        ),
      );
      // never wider than 340, and always in proportion
      final size = tester.getSize(_canvas);
      expect(size.width, 340);
      expect(size.height, closeTo(340 * 200 / 300, 0.01));
    });
  });

  group('smoothing', () {
    test('a smoothed curve stays between the points it joins', () {
      const pts = [
        Offset.zero,
        Offset(1, 10),
        Offset(2, 10.5),
        Offset(3, 0),
        Offset(6, 0),
        Offset(7, 40),
      ];
      final curve = smoothThrough(pts, steps: 20);
      expect(curve.first, pts.first);
      expect(curve.last, pts.last);
      for (var i = 0; i < pts.length - 1; i++) {
        final piece = curve.sublist(i * 20, (i + 1) * 20 + 1);
        final lo = pts[i].dy < pts[i + 1].dy ? pts[i].dy : pts[i + 1].dy;
        final hi = pts[i].dy > pts[i + 1].dy ? pts[i].dy : pts[i + 1].dy;
        for (final p in piece) {
          expect(p.dy, inInclusiveRange(lo - 1e-9, hi + 1e-9));
          expect(p.dx, inInclusiveRange(pts[i].dx, pts[i + 1].dx));
        }
      }
      // the level stretch stays level
      expect(curve.sublist(60, 81).every((p) => p.dy == 0), isTrue);
    });

    test('a path that doubles back is smoothed along its length', () {
      const pts = [Offset.zero, Offset(10, 5), Offset(4, 12), Offset(4, 20)];
      final curve = smoothThrough(pts);
      expect(curve.first, pts.first);
      expect(curve.last, pts.last);
      for (final p in curve) {
        expect(p.dx, inInclusiveRange(-1e-9, 10 + 1e-9));
        expect(p.dy, inInclusiveRange(-1e-9, 20 + 1e-9));
      }
    });

    test('two points, repeated points and no points pass through', () {
      expect(smoothThrough(const []), isEmpty);
      expect(smoothThrough(const [Offset(1, 1)]), const [Offset(1, 1)]);
      expect(
        smoothThrough(const [Offset(1, 1), Offset(1, 1), Offset(2, 3)]),
        const [Offset(1, 1), Offset(2, 3)],
      );
    });
  });
}
