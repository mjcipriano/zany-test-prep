import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/formula.dart';
import 'package:zany_test_prep/domain/models/reference_sheet.dart';
import 'package:zany_test_prep/features/reference/formula_layout.dart';
import 'package:zany_test_prep/features/reference/shape_drawing.dart';

import '../helpers/fonts.dart';
import '../helpers/pump_app.dart';

/// Exams that give a sheet the app has, and which one.
const _sheets = {
  'sat': 'satmath',
  'psat': 'satmath',
  'psat89': 'satmath',
  'apstats': 'apstats',
  'apphysics1': 'apphysics1',
  'apchem': 'apchem',
  'apbio': 'apbio',
  'apes': 'apes',
  'apcsp': 'apcsp',
};

/// Every formula line of [sheet], shapes included.
Iterable<FormulaItem> _formulas(ReferenceSheet sheet) => sheet.sections
    .expand((s) => s.items)
    .map(
      (i) => switch (i) {
        FormulaItem() => i,
        ShapeItem(:final formula) => formula,
        _ => null,
      },
    )
    .nonNulls;

/// Every string the app draws with [MaybeMath] rather than as a formula.
Iterable<String> _labels(ReferenceSheet sheet) sync* {
  for (final f in _formulas(sheet)) {
    yield f.label;
    yield f.note;
    yield* f.lines.map((l) => l.name);
  }
  for (final item in sheet.sections.expand((s) => s.items)) {
    if (item is SymbolsItem) yield* item.rows.expand((r) => r);
    if (item is TableItem) {
      yield* item.headers;
      // What to type on a keyboard is not markup.
      final markup = item.headers.length - (item.typed ? 1 : 0);
      yield* item.rows.expand((r) => r.take(markup));
      yield item.note;
    }
  }
}

void main() {
  final repo = testReferenceRepository();

  group('index', () {
    test(
      'has every exam the app ships, and the right sheet for each',
      () async {
        final index = await repo.index();
        final exams =
            (jsonDecode(File('assets/content/exams.json').readAsStringSync())
                    as Map)['enabled']
                as List;
        expect(index.examIds.toSet(), exams.toSet());
        for (final exam in index.examIds) {
          expect(index[exam]!.sheetId, _sheets[exam], reason: exam);
        }
      },
    );

    test('an exam without a sheet does not pretend to have one', () async {
      final index = await repo.index();
      for (final exam in index.examIds.where((e) => !_sheets.containsKey(e))) {
        final entry = index[exam]!;
        expect(entry.covers(null), isFalse, reason: exam);
        expect(entry.covers('math'), isFalse, reason: exam);
      }
      expect(index['act']!.note, contains('gives no formula sheet'));
      expect(index['apush']!.note, isEmpty);
    });

    test('the SAT sheet is for Math, an AP sheet for every question', () async {
      final index = await repo.index();
      expect(index['sat']!.covers('math'), isTrue);
      expect(index['sat']!.covers('reading_writing'), isFalse);
      expect(index['sat']!.covers(null), isTrue);
      expect(index['apchem']!.covers('chemistry'), isTrue);
    });

    test('missing or odd fields give no sheet rather than a crash', () {
      final index = ReferenceIndex.fromJson({
        'exams': {'sat': 'nonsense', 'act': <String, Object?>{}},
      });
      expect(index['sat']!.covers(null), isFalse);
      expect(index['act']!.gives, isFalse);
      expect(index['other'], isNull);
      expect(ReferenceIndex.fromJson({}).examIds, isEmpty);
    });
  });

  group('sheets', () {
    for (final id in _sheets.values.toSet()) {
      test('$id: every entry is read and can be drawn', () async {
        final sheet = await repo.sheet(id);
        final raw =
            jsonDecode(File('content/reference/$id.json').readAsStringSync())
                as Map;
        expect(sheet.id, id);
        expect(sheet.sections, isNotEmpty);
        for (final (i, section) in sheet.sections.indexed) {
          final items = ((raw['sections'] as List)[i] as Map)['items'] as List;
          // An unknown type is dropped, so a count shows a typo in the data.
          expect(section.items.length, items.length, reason: section.id);
        }
        for (final f in _formulas(sheet)) {
          for (final line in f.lines) {
            expect(() => parseMath(line.math), returnsNormally);
            expect(speakMath(line.math), isNot(matches(r'[\\^_{}]')));
          }
        }
        for (final label in _labels(sheet).where(hasMathMarkup)) {
          expect(() => parseMath(label), returnsNormally, reason: label);
          expect(speakMath(label, prose: true), isNot(matches(r'[\\^_{}]')));
        }
        for (final s in sheet.sections.expand((s) => s.items)) {
          if (s is ShapeItem) {
            expect(ShapeDrawing.descriptions, contains(s.shape));
          }
        }
      });
    }

    test('an unknown kind of entry is left out', () {
      final section = ReferenceSection.fromJson({
        'id': 'a',
        'title': 'A',
        'items': [
          {'type': 'hologram'},
          {'type': 'fact', 'text': 'Kept.'},
        ],
      });
      expect(section.items.single, isA<FactItem>());
    });
  });

  group('formula markup', () {
    test('scripts belong to the character before them', () {
      final row = parseMath('v_x^2 = a_{12}t') as MathRow;
      final first = row.children.first as MathScript;
      expect((first.base as MathText).text, 'v');
      expect((first.sub! as MathText).text, 'x');
      expect((first.sup! as MathText).text, '2');
      expect((row.children[1] as MathText).text, ' = ');
      expect(((row.children[2] as MathScript).sub! as MathText).text, '12');
      expect((row.children[3] as MathText).text, 't');
    });

    test('commands nest', () {
      final root = parseMath(r'\sqrt{\frac{\hat{p}_1}{n}}') as MathRoot;
      final fraction = root.body as MathFraction;
      final script = fraction.top as MathScript;
      expect((script.base as MathAccent).kind, MathAccentKind.hat);
    });

    test('a mistake is an error, not a wrong formula', () {
      for (final bad in [r'\frak{a}{b}', r'\frac{a}', 'x^', '{x}}', r'\ x']) {
        expect(() => parseMath(bad), throwsFormatException, reason: bad);
      }
    });

    test('is read out in words', () {
      const spoken = {
        r'\bar{x} = \frac{1}{n}Σx_i':
            'x bar equals 1 over n, the sum of x sub i',
        r'V = \frac{4}{3}πr^3': 'V equals four thirds pi r cubed',
        r'\frac{σ}{\sqrt{n}}': 'sigma over the square root of n',
        r'P(A ∪ B) = P(A) + P(B)': 'P of A or B, equals P of A, plus P of B',
        r'ΔG° = −RT ln K': 'delta G standard equals minus R T ln K',
        r'K_w = [H_3O^+][OH^−]':
            'K sub w equals concentration of H sub 3 O plus concentration of '
            'O H minus',
        r'F \propto \frac{q_1q_2}{r^2}':
            'F is proportional to q sub 1 q sub 2 over r squared',
        r'\choose{n}{x}p^x': 'n choose x, p to the power x',
        r'\frac{a + b}{c}': 'the fraction a plus b, over c, end fraction',
        'pH = 7': 'pH equals 7',
        'I′ = I_{cm} + Md^2':
            'I prime equals I sub center of mass plus M d squared',
        r'\frac{τ_{net}}{I_{sys}}': 'tau sub net over I sub system',
      };
      for (final MapEntry(key: math, value: words) in spoken.entries) {
        expect(speakMath(math), words, reason: math);
      }
    });

    test('labels keep their words', () {
      expect(
        speakMath(r'Two means, \bar{x}_1 − \bar{x}_2', prose: true),
        'Two means, x bar sub 1 minus x bar sub 2',
      );
      expect(
        speakMath('about 10 m/s^2', prose: true),
        'about 10 m per s squared',
      );
      expect(speakMath('Mean (of all)', prose: true), 'Mean (of all)');
    });
  });

  group('formula layout', () {
    setUpAll(loadRealFonts);

    FormulaLayout layout(String math, double width, {double size = 19}) =>
        FormulaLayout(
          parseMath(math),
          size: size,
          style: formulaStyle(const TextStyle(color: Colors.black)),
        )..fit(width);

    test('a long formula breaks at the equals sign', () {
      const math = 'P_1 + ρgy_1 = P_2 + ρgy_2 + ρgy_3';
      final wide = layout(math, 1000), narrow = layout(math, 200);
      expect(narrow.extent.width, lessThanOrEqualTo(200));
      expect(narrow.extent.height, greaterThan(wide.extent.height * 1.8));
      expect(narrow.extent.height, lessThan(wide.extent.height * 2.6));
    });

    test('raised and lowered text make a formula taller', () {
      final plain = layout('x', 100).extent.height;
      expect(layout('x^2', 100).extent.height, greaterThan(plain));
      expect(layout('x_1', 100).extent.height, greaterThan(plain));
      expect(
        layout(r'\frac{x}{y}', 100).extent.height,
        greaterThan(plain * 1.8),
      );
    });

    test('every formula fits a phone without shrinking', () async {
      // 360 wide, less the page padding (32), the card's (28) and its edge.
      const room = 296.0;
      // Beside a drawing there is less.
      const beside = room - 124 - 14;
      for (final id in _sheets.values.toSet()) {
        final sheet = await repo.sheet(id);
        for (final item in sheet.sections.expand((s) => s.items)) {
          final (lines, width) = switch (item) {
            FormulaItem(:final lines) => (lines, room),
            ShapeItem(:final formula) => (formula.lines, beside),
            _ => (const <FormulaLine>[], room),
          };
          for (final line in lines) {
            expect(
              layout(line.math, width).extent.width,
              lessThanOrEqualTo(width),
              reason: line.math,
            );
          }
        }
      }
    }, skip: !kRealFontsAvailable);
  });
}
