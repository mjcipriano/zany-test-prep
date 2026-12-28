import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/domain/services/scoring.dart';
import 'package:zany_test_prep/domain/services/timed_test.dart';
import 'package:zany_test_prep/features/home/skill_path.dart';

import '../helpers/adaptive_fixtures.dart';

const _apExams = [
  'apprecalc',
  'apcalcab',
  'apcalcbc',
  'apstats',
  'apphysics1',
  'apchem',
  'apbio',
  'apes',
  'apcsp',
  'apush',
  'apworld',
  'apeuro',
  'apgov',
  'apmacro',
  'apmicro',
  'appsych',
  'aphug',
  'aplang',
  'aplit',
];

/// The courses whose exam has five answer choices (FIVE_CHOICES in
/// tools/content_gen/ap_exams.py); the others have four.
const _fiveChoices = {'aphug', 'apmacro', 'apmicro'};

void main() {
  group('AP score scale', () {
    const scoring = ExamScoring(ScoringSpec(scale: ScoreScale.ap5));

    test('parses from exam.yaml and labels itself', () {
      final spec = ScoringSpec.fromJson({'type': 'ap_5'});
      expect(spec.scale, ScoreScale.ap5);
      expect(spec.compositeLabel, 'Estimated AP score');
    });

    test('maps accuracy to 1-5 at the cut-offs', () {
      expect(scoring.sectionScore(0, 45), 1);
      expect(scoring.sectionScore(13, 45), 1); // 29%
      expect(scoring.sectionScore(14, 45), 2); // 31%
      expect(scoring.sectionScore(21, 45), 3); // 47%
      expect(scoring.sectionScore(27, 45), 4); // 60%
      expect(scoring.sectionScore(34, 45), 5); // 76%
      expect(scoring.sectionScore(45, 45), 5);
      expect(scoring.sectionScore(0, 0), 1);
    });

    test('never decreases as the raw score rises, and stays in range', () {
      final table = scoring.conversionTable(60);
      for (var i = 1; i < table.length; i++) {
        expect(table[i], greaterThanOrEqualTo(table[i - 1]));
      }
      expect(table.first, scoring.sectionMin);
      expect(table.last, scoring.sectionMax);
      expect(scoring.sectionMin, 1);
      expect(scoring.sectionMax, 5);
    });

    test('a one-section exam reports that section as its composite', () {
      expect(scoring.composite({'calculus': 4}), 4);
      expect(scoring.compositeMax(['calculus']), 5);
      expect(scoring.formatSection(3), '3');
      expect(scoring.compositeCaption(['calculus']), contains('1–5'));
    });
  });

  for (final id in _apExams) {
    group('$id bundle', () {
      final bundle = realBundle(id);

      test('is one domain on the AP scale with a one- or two-part test', () {
        expect(bundle.exam.scoring.scale, ScoreScale.ap5);
        expect(bundle.domainIds, hasLength(1));
        final plan = bundle.exam.timedTest;
        expect(plan.modules.length, inInclusiveRange(1, 2));
        expect(bundle.exam.unitHeadings, isTrue);
        expect(
          plan.modules.every((m) => m.domain == bundle.domainIds.single),
          isTrue,
        );
        expect(plan.adaptive.enabled, isFalse);
      });

      test('every lesson has questions with all their choices, and a '
          'mini-lesson', () {
        final choices = _fiveChoices.contains(id) ? 5 : 4;
        for (final lesson in bundle.lessons) {
          final qs = bundle.questionsFor(lesson);
          expect(qs.length, greaterThanOrEqualTo(8), reason: lesson.id);
          expect(lesson.teachingCard.screens.length, greaterThanOrEqualTo(2));
          for (final q in qs) {
            expect(q.choices, hasLength(choices), reason: q.id);
            expect(q.correct, isNotNull, reason: q.id);
          }
        }
      });

      test('has enough questions to fill the practice test', () {
        final need = bundle.exam.timedTest.totalQuestions;
        expect(bundle.questions.length, greaterThan(need * 4));
      });

      test('the path shows each unit once, in order', () {
        final lessons = bundle.lessonsForDomain(bundle.domainIds.single);
        final units = groupIntoUnits(lessons);
        final headings = sectionHeadings(bundle, units);
        expect(headings.first, matches(RegExp(r'^(Unit|Period|Big Idea) 1 ·')));
        final shown = headings.whereType<String>().toList();
        expect(shown.toSet(), hasLength(shown.length));
        expect(shown.length, greaterThanOrEqualTo(3));
      });

      test('units are broken into topic-level skills', () {
        final lessons = bundle.lessonsForDomain(bundle.domainIds.single);
        final units = groupIntoUnits(lessons);
        final headings = sectionHeadings(bundle, units).whereType<String>();
        // more skills than units: at least one unit holds several topics
        expect(units.length, greaterThan(headings.length));
        expect(units.length, greaterThanOrEqualTo(10));
      });
    });
  }

  test('SAT and ACT paths get no unit headings', () {
    for (final id in ['sat', 'psat', 'psat89', 'act']) {
      final bundle = realBundle(id);
      for (final domain in bundle.domainIds) {
        final units = groupIntoUnits(bundle.lessonsForDomain(domain));
        expect(
          sectionHeadings(bundle, units).whereType<String>(),
          isEmpty,
          reason: '$id/$domain',
        );
      }
    }
  });

  test('the PSAT is the SAT layout on a 320-1520 scale', () {
    final psat = realBundle('psat');
    final sat = realBundle('sat');
    expect(psat.exam.scoring.scale, ScoreScale.psat1520);
    expect(psat.exam.timedTest.adaptive.enabled, isTrue);
    expect(
      [for (final m in psat.exam.timedTest.modules) (m.count, m.minutes)],
      [for (final m in sat.exam.timedTest.modules) (m.count, m.minutes)],
    );
    expect(psat.domainIds, sat.domainIds);
    // Three lessons for each of the SAT's skills but circles, inference from
    // data and concision, which this test leaves out.
    Set<String> skills(ContentBundle b) => {for (final l in b.lessons) l.skill};
    expect(skills(sat).difference(skills(psat)), {
      'circles',
      'statistical_inference',
      'concision',
    });
    expect(psat.lessons, hasLength(3 * skills(psat).length));
    final scoring = ExamScoring(psat.exam.scoring);
    expect(scoring.compositeMax(psat.domainIds), 1520);
    // its own questions, not the SAT's
    expect(psat.questions.first.id, startsWith('psat-'));
  });

  test(
    'the exam list offers the SAT, both PSATs, the ACT and nineteen AP courses',
    () {
      final index =
          jsonDecode(File('assets/content/exams.json').readAsStringSync())
              as Map<String, dynamic>;
      expect(index['enabled'], ['sat', 'psat', 'psat89', 'act', ..._apExams]);
      final names = [
        for (final e in index['exams'] as List) (e as Map)['name'],
      ];
      expect(
        names,
        containsAll(['PSAT', 'PSAT 8/9', 'AP Physics 1', 'APUSH', 'AP Lit']),
      );
      // The picker prints these headings, one per run of exams.
      final infos = [
        for (final e in index['exams'] as List) ExamInfo.fromJson(e),
      ];
      final groups = ExamInfo.grouped(infos);
      expect(
        [for (final g in groups) g.$1],
        [
          'College admission',
          'AP Math & Science',
          'AP History & Social Science',
          'AP English',
        ],
      );
      expect([for (final g in groups) g.$2.length], [4, 9, 8, 2]);
      expect(groups.first.$2.map((e) => e.id), [
        'sat',
        'psat',
        'psat89',
        'act',
      ]);
    },
  );

  test('the PSAT 8/9 is the PSAT layout on a 240-1440 scale', () {
    final younger = realBundle('psat89');
    final psat = realBundle('psat');
    expect(younger.exam.scoring.scale, ScoreScale.psat1440);
    expect(
      [for (final m in younger.exam.timedTest.modules) (m.count, m.minutes)],
      [for (final m in psat.exam.timedTest.modules) (m.count, m.minutes)],
    );
    expect(younger.domainIds, psat.domainIds);
    final scoring = ExamScoring(younger.exam.scoring);
    expect(scoring.compositeMax(younger.domainIds), 1440);
    expect(younger.questions.first.id, startsWith('psat89-'));
    // What its framework leaves out besides (docs/fact-checks/v320-psat.md).
    Set<String> skills(ContentBundle b) => {for (final l in b.lessons) l.skill};
    expect(skills(psat).difference(skills(younger)), {
      'trigonometry',
      'absolute_value',
      'nonlinear_equations',
    });
    expect(skills(younger).difference(skills(psat)), isEmpty);
  });

  test('no question is on two tests of the SAT suite', () {
    // tools/content_gen/suite_split.py; tools/tests/test_suite_split.py also
    // compares the texts.
    String key(Question q) => [
      q.prompt,
      q.stimulus?.text ?? '',
      '${q.stimulus?.table?.rows}',
      '${q.stimulus?.figure}',
      for (final part in q.stimulus?.parts ?? const <Stimulus>[])
        part.text ?? '',
      for (final c in [...q.choices]..sort((a, b) => a.text.compareTo(b.text)))
        c.text,
      '${q.answer?.value}',
    ].join('|');
    final on = <String, String>{};
    for (final id in ['sat', 'psat', 'psat89']) {
      for (final q in realBundle(id).questions) {
        final first = on.putIfAbsent(key(q), () => q.id);
        expect(first.split('-').first, id, reason: '${q.id} is also $first');
      }
    }
  });

  test('the AP Lit practice test is five texts, two or more of each kind', () {
    final bundle = realBundle('aplit');
    final place = {
      for (var i = 0; i < bundle.questions.length; i++)
        bundle.questions[i].id: i,
    };
    for (final seed in [1, 2, 3, 4]) {
      final module = TestAssembler(
        bundle.questions,
        bundle.exam.timedTest,
        Random(seed),
      ).buildModule(0);
      expect(module, hasLength(55));
      expect(module.every((q) => q.passageSetId != null), isTrue);
      expect(module.map((q) => q.passageSetId).toSet(), hasLength(5));
      var poems = 0;
      for (var i = 0; i < 55; i += 11) {
        final run = module.sublist(i, i + 11);
        expect(run.map((q) => q.passageSetId).toSet(), hasLength(1));
        expect(run.map((q) => q.stimulus?.title).toSet(), hasLength(1));
        // a text's questions stay in the order they have in the course
        final places = [for (final q in run) place[q.id]!];
        expect(places, [...places]..sort());
        if (run.first.tags.contains('poetry')) poems++;
      }
      expect(poems, inInclusiveRange(2, 3));
    }
  });

  test('the ACT English section is five essays of ten questions', () {
    final bundle = realBundle('act');
    for (final seed in [1, 2, 3]) {
      final module = TestAssembler(
        bundle.questions,
        bundle.exam.timedTest,
        Random(seed),
      ).buildModule(0);
      expect(module, hasLength(50));
      for (var start = 0; start < 50; start += 10) {
        final essay = module.sublist(start, start + 10);
        expect(essay.map((q) => q.passageSetId).toSet(), hasLength(1));
        expect(essay.first.passageSetId, startsWith('essay-'));
        expect(essay.every((q) => q.stimulus != null), isTrue);
      }
      expect(module.map((q) => q.passageSetId).toSet(), hasLength(5));
      int of(String genre) => [
        for (var i = 0; i < 50; i += 10)
          if (module[i].tags.contains('genre:$genre')) i,
      ].length;
      expect(of('narrative'), inInclusiveRange(1, 2));
      expect(of('argument'), inInclusiveRange(1, 2));
      expect(of('informative'), inInclusiveRange(2, 3));
    }
  });

  test('the ACT Reading section is one passage set of each genre', () {
    final bundle = realBundle('act');
    for (final seed in [1, 2, 3]) {
      final module = TestAssembler(
        bundle.questions,
        bundle.exam.timedTest,
        Random(seed),
      ).buildModule(2);
      expect(module, hasLength(36));
      for (final (i, genre) in [
        'literary',
        'social',
        'humanities',
        'natural',
      ].indexed) {
        final set = module.sublist(i * 9, i * 9 + 9);
        expect(set.map((q) => q.passageSetId).toSet(), hasLength(1));
        expect(set.every((q) => q.tags.contains('genre:$genre')), isTrue);
      }
    }
  });

  test('the ACT Science section is six passage sets in the test\'s mix', () {
    final bundle = realBundle('act');
    for (final seed in [1, 2, 3]) {
      final module = TestAssembler(
        bundle.questions,
        bundle.exam.timedTest,
        Random(seed),
      ).buildModule(3);
      expect(module, hasLength(40));
      expect(module.every((q) => q.domain == 'science'), isTrue);
      final kinds = <String, int>{};
      for (var start = 0; start < 36; start += 6) {
        final set = module.sublist(start, start + 6);
        expect(set.map((q) => q.passageSetId).toSet(), hasLength(1));
        expect(set.first.passageSetId, startsWith('sci-'));
        expect(set.every((q) => q.stimulus!.isSet), isTrue);
        expect(set.first.stimulus!.parts.length, greaterThanOrEqualTo(3));
        for (final kind in [
          'data-representation',
          'research-summaries',
          'conflicting-viewpoints',
        ]) {
          if (set.first.tags.contains(kind)) {
            kinds[kind] = (kinds[kind] ?? 0) + 1;
          }
        }
      }
      expect(kinds, {
        'data-representation': 2,
        'research-summaries': 3,
        'conflicting-viewpoints': 1,
      });
      final sets = module.sublist(0, 36).map((q) => q.passageSetId).toSet();
      expect(sets, hasLength(6));
      final singles = module.sublist(36);
      expect(singles.every((q) => q.passageSetId == null), isTrue);
    }
  });

  test('ten AP practice tests end with their data, reasoning or multi-step '
      'questions and keep every unit near its share', () {
    // How many of each kind, in the order they are shown.
    const counts = {
      'apbio': [20, 6],
      'apchem': [20, 8],
      'appsych': [24],
      'apgov': [18],
      'aphug': [18],
      'apphysics1': [14, 6],
      'apmicro': [18],
      'apmacro': [18],
      'apes': [8],
      'apstats': [7],
    };
    for (final entry in counts.entries) {
      final bundle = realBundle(entry.key);
      final spec = bundle.exam.timedTest.modules.single;
      final total = spec.shares.values.fold(0.0, (s, x) => s + x);
      for (final seed in [1, 2, 3]) {
        final module = TestAssembler(
          bundle.questions,
          bundle.exam.timedTest,
          Random(seed),
        ).buildModule(0);
        expect(module, hasLength(spec.count), reason: entry.key);
        expect(module.map((q) => q.id).toSet(), hasLength(spec.count));
        expect(spec.quotas.map((q) => q.count), entry.value);
        final tags = [for (final q in spec.quotas) q.tag];
        var from = spec.count - entry.value.fold<int>(0, (s, n) => s + n);
        bool setAside(Question q) => q.tags.any(tags.contains);
        expect(module.sublist(0, from).any(setAside), isFalse);
        for (final quota in spec.quotas) {
          final group = module.sublist(from, from += quota.count);
          expect(group.every((q) => q.tags.contains(quota.tag)), isTrue);
        }
        for (final share in spec.shares.entries) {
          final want = spec.count * share.value / total;
          final got = module.where((q) => q.section == share.key).length;
          expect(got, closeTo(want, 1.01), reason: '${entry.key} $share');
        }
      }
    }
  });

  test('only the harder math module of the SAT suite takes multi-step '
      'questions; ACT Math ends with eight', () {
    bool several(Question q) => q.tags.contains('multistep');
    const counts = {'sat': 6, 'psat': 5, 'psat89': 4};
    for (final entry in counts.entries) {
      final bundle = realBundle(entry.key);
      for (final route in [SectionRoute.harder, SectionRoute.easier]) {
        final test = TestAssembler(
          bundle.questions,
          bundle.exam.timedTest,
          Random(5),
        );
        expect(test.buildModule(2).any(several), isFalse, reason: entry.key);
        final second = test.buildModule(3, route: route);
        final want = route == SectionRoute.harder ? entry.value : 0;
        expect(second.where(several), hasLength(want), reason: entry.key);
      }
    }
    final act = realBundle('act');
    final math = TestAssembler(
      act.questions,
      act.exam.timedTest,
      Random(5),
    ).buildModule(1);
    expect(math.sublist(0, 37).any(several), isFalse);
    expect(math.sublist(37).every(several), isTrue);
  });

  test('the AP history practice tests open with eighteen sets of three', () {
    for (final exam in ['apush', 'apworld', 'apeuro']) {
      final bundle = realBundle(exam);
      for (final seed in [1, 2, 3]) {
        final module = TestAssembler(
          bundle.questions,
          bundle.exam.timedTest,
          Random(seed),
        ).buildModule(0);
        expect(module, hasLength(55), reason: exam);
        final sets = module.sublist(0, 54);
        expect(sets.every((q) => q.tags.contains('source-set')), isTrue);
        for (var i = 0; i < 54; i += 3) {
          final one = sets.sublist(i, i + 3);
          expect(one.map((q) => q.passageSetId).toSet(), hasLength(1));
        }
        expect(sets.map((q) => q.passageSetId).toSet(), hasLength(18));
        final rest = module.sublist(54);
        expect(rest.any((q) => q.tags.contains('source-set')), isFalse);
      }
    }
  });

  test('the calculus-style tests end each part with multi-step questions', () {
    for (final exam in ['apcalcab', 'apcalcbc', 'apprecalc']) {
      final bundle = realBundle(exam);
      final test = TestAssembler(
        bundle.questions,
        bundle.exam.timedTest,
        Random(4),
      );
      for (final (i, count) in [5, 2].indexed) {
        final module = test.buildModule(i);
        bool several(Question q) => q.tags.contains('multistep');
        expect(module.where(several), hasLength(count), reason: exam);
        expect(module.reversed.take(count).every(several), isTrue);
      }
    }
  });

  test(
    'the AP CSP practice test has a reading set and ends with two-answer questions',
    () {
      final bundle = realBundle('apcsp');
      for (final seed in [1, 2, 3]) {
        final module = TestAssembler(
          bundle.questions,
          bundle.exam.timedTest,
          Random(seed),
        ).buildModule(0);
        expect(module, hasLength(70));
        final set = module.sublist(0, 5);
        expect(set.map((q) => q.passageSetId).toSet(), hasLength(1));
        expect(set.first.passageSetId, isNotNull);
        final singles = module.sublist(5, 62);
        expect(singles.every((q) => q.passageSetId == null), isTrue);
        expect(singles.any((q) => q.tags.contains('select-two')), isFalse);
        expect(singles.where((q) => q.stimulus?.isCode ?? false), isNotEmpty);
        final pairs = module.sublist(62);
        expect(pairs.every((q) => q.tags.contains('select-two')), isTrue);
        for (final q in pairs) {
          expect(q.choices.map((c) => c.text), everyElement(contains(' and ')));
        }
      }
    },
  );

  test('AP Computer Science Principles shows programs as code', () {
    final bundle = realBundle('apcsp');
    final programs = [
      for (final q in bundle.questions)
        if (q.stimulus?.isCode ?? false) q,
    ];
    expect(programs.length, greaterThan(240));
    expect(
      programs.where((q) => q.stimulus!.text!.contains('←')).length,
      greaterThan(40),
    );
    for (final q in programs) {
      // the exam's pseudocode, not a real language
      expect(
        q.stimulus!.text,
        anyOf(
          contains('DISPLAY'),
          contains('RETURN'),
          contains('MOVE_FORWARD'),
        ),
      );
      expect(q.stimulus!.text, isNot(contains('==')));
    }
  });

  test('the AP Lang practice test is two long passages, then three drafts', () {
    final bundle = realBundle('aplang');
    for (final seed in [1, 2, 3]) {
      final module = TestAssembler(
        bundle.questions,
        bundle.exam.timedTest,
        Random(seed),
      ).buildModule(0);
      expect(module, hasLength(45));
      expect(module.every((q) => q.passageSetId != null), isTrue);
      final reading = module.sublist(0, 24);
      final writing = module.sublist(24);
      expect(reading.every((q) => q.tags.contains('reading')), isTrue);
      expect(writing.every((q) => q.tags.contains('writing-draft')), isTrue);
      // One text printed before 1900 and one since, each of the exam's length.
      expect(reading.first.tags, contains('reading-earlier'));
      expect(reading.last.tags, contains('reading-later'));
      for (final q in reading) {
        expect(
          q.stimulus!.text!.split(RegExp(r'\s+')).length,
          greaterThan(550),
        );
      }
      for (var i = 0; i < 24; i += 12) {
        final run = reading.sublist(i, i + 12);
        expect(run.map((q) => q.passageSetId).toSet(), hasLength(1));
      }
      for (final (start, size) in [(0, 8), (8, 8), (16, 5)]) {
        final run = writing.sublist(start, start + size);
        expect(run.map((q) => q.passageSetId).toSet(), hasLength(1));
      }
      expect(module.map((q) => q.passageSetId).toSet(), hasLength(5));
    }
  });

  test('AP U.S. History mixes source passages into every lesson tier', () {
    final bundle = realBundle('apush');
    for (final lesson in bundle.lessons) {
      final qs = bundle.questionsFor(lesson);
      expect(
        qs.where((q) => q.stimulus != null),
        isNotEmpty,
        reason: lesson.id,
      );
    }
  });

  test('the SAT and ACT now cover the gap skills', () {
    final sat = realBundle('sat'), act = realBundle('act');
    Set<String> skills(b) => {for (final l in b.lessons) l.skill as String};
    expect(
      skills(sat),
      containsAll([
        'nonlinear_equations',
        'statistical_inference',
        'angles_polygons',
      ]),
    );
    expect(
      skills(act),
      containsAll([
        'nonlinear_equations',
        'matrices_vectors',
        'trig_functions',
      ]),
    );
    // ACT Math has four choices, as the test has had since 2025.
    final q = act.questions.firstWhere((q) => q.skill == 'matrices_vectors');
    expect(q.choices, hasLength(4));
  });
}
