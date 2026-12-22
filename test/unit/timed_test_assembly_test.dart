import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/content_bundle.dart';
import 'package:zany_test_prep/domain/models/difficulty.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/domain/services/scoring.dart';
import 'package:zany_test_prep/domain/services/timed_test.dart';

const _difficulties = ['easy', 'medium', 'hard'];

/// A bundle with [perDomain] questions per domain, difficulties cycling
/// easy/medium/hard (or all [only] when given). Every answer is "A".
ContentBundle _bundle(Map<String, int> perDomain, {String? only}) =>
    ContentBundle.fromJson({
      'exam': {
        'exam_id': 'x',
        'exam_name': 'X',
        'domains': perDomain.keys.toList(),
      },
      'skills': {
        'domains': [
          for (final d in perDomain.keys)
            {
              'id': d,
              'name': d,
              'sections': [
                {
                  'id': 's',
                  'name': 's',
                  'skills': [
                    {'id': 'k', 'name': 'k'},
                  ],
                },
              ],
            },
        ],
      },
      'lessons': [],
      'questions': [
        for (final e in perDomain.entries)
          for (var i = 0; i < e.value; i++)
            {
              'question_id': '${e.key}-$i',
              'exam_id': 'x',
              'domain': e.key,
              'section': 's',
              'skill': 'k',
              'lesson_id': 'l',
              'difficulty': only ?? _difficulties[i % 3],
              'question_type': 'multiple_choice',
              'estimated_time_seconds': 30,
              'prompt': 'p',
              'explanation': 'e',
              'choices': [
                {'id': 'A', 'text': 'a', 'rationale': 'r'},
                {'id': 'B', 'text': 'b', 'rationale': 'r'},
              ],
              'correct_choice': 'A',
            },
      ],
    });

/// One domain, "d", whose sections hold the given numbers of questions,
/// difficulties cycling easy/medium/hard within each section.
ContentBundle _sectionedBundle(Map<String, int> perSection) =>
    ContentBundle.fromJson({
      'exam': {
        'exam_id': 'x',
        'exam_name': 'One domain whose sections differ in size',
        'domains': ['d'],
      },
      'skills': {
        'domains': [
          {
            'id': 'd',
            'name': 'd',
            'sections': [
              for (final s in perSection.keys)
                {
                  'id': s,
                  'name': s,
                  'skills': [
                    {'id': 'k$s', 'name': 'k$s'},
                  ],
                },
            ],
          },
        ],
      },
      'lessons': [],
      'questions': [
        for (final e in perSection.entries)
          for (var i = 0; i < e.value; i++)
            {
              'question_id': '${e.key}-$i',
              'exam_id': 'x',
              'domain': 'd',
              'section': e.key,
              'skill': 'k${e.key}',
              'lesson_id': 'l',
              'difficulty': _difficulties[i % 3],
              'question_type': 'multiple_choice',
              'estimated_time_seconds': 30,
              'prompt': 'p',
              'explanation': 'e',
              'choices': [
                {'id': 'A', 'text': 'a', 'rationale': 'r'},
                {'id': 'B', 'text': 'b', 'rationale': 'r'},
              ],
              'correct_choice': 'A',
            },
      ],
    });

Map<String, int> _bySection(List<Question> qs) {
  final out = <String, int>{};
  for (final q in qs) {
    out[q.section] = (out[q.section] ?? 0) + 1;
  }
  return out;
}

const _satModules = [
  TestModule(name: 'RW1', domain: 'reading_writing', count: 27, minutes: 32),
  TestModule(name: 'RW2', domain: 'reading_writing', count: 27, minutes: 32),
  TestModule(name: 'M1', domain: 'math', count: 22, minutes: 35),
  TestModule(name: 'M2', domain: 'math', count: 22, minutes: 35),
];

const _satPlan = TimedTestPlan(
  modules: _satModules,
  adaptive: AdaptiveSpec(enabled: true),
);

Map<Difficulty, int> _mix(List<Question> qs) => {
  for (final d in Difficulty.values)
    d: qs.where((q) => q.difficulty == d).length,
};

bool _ascending(List<Question> qs) {
  for (var i = 1; i < qs.length; i++) {
    if (qs[i].difficulty.index < qs[i - 1].difficulty.index) return false;
  }
  return true;
}

void main() {
  group('section shares', () {
    const shares = {'a': 1.0, 'b': 2.0, 'c': 1.0};

    test('a linear module is dealt in the shares, whatever the pool', () {
      final bundle = _sectionedBundle({'a': 200, 'b': 20, 'c': 20});
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(
              name: 'M',
              domain: 'd',
              count: 20,
              minutes: 20,
              shares: shares,
            ),
          ],
        ),
        Random(3),
      );
      final module = a.buildModule(0);
      expect(_bySection(module), {'a': 5, 'b': 10, 'c': 5});
      expect(module.map((q) => q.id).toSet(), hasLength(20));
    });

    test('without shares the pool decides, as before', () {
      final bundle = _sectionedBundle({'a': 200, 'b': 20, 'c': 20});
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(name: 'Module', domain: 'd', count: 20, minutes: 20),
          ],
        ),
        Random(3),
      );
      expect(_bySection(a.buildModule(0))['a'], greaterThan(10));
    });

    test('a section that runs short is made up from the others', () {
      final bundle = _sectionedBundle({'a': 100, 'b': 4, 'c': 100});
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(
              name: 'M',
              domain: 'd',
              count: 20,
              minutes: 20,
              shares: shares,
            ),
          ],
        ),
        Random(3),
      );
      final module = a.buildModule(0);
      expect(module, hasLength(20));
      expect(_bySection(module)['b'], 4);
    });

    test('adaptive modules keep the shares and the difficulty mix', () {
      final bundle = _sectionedBundle({'a': 300, 'b': 30});
      const even = {'a': 1.0, 'b': 1.0};
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(
              name: 'M1',
              domain: 'd',
              count: 12,
              minutes: 20,
              shares: even,
            ),
            TestModule(
              name: 'M2',
              domain: 'd',
              count: 12,
              minutes: 20,
              shares: even,
            ),
          ],
          adaptive: AdaptiveSpec(enabled: true),
        ),
        Random(5),
      );
      final first = a.buildModule(0);
      expect(_bySection(first), {'a': 6, 'b': 6});
      expect(_mix(first), {
        Difficulty.easy: 4,
        Difficulty.medium: 4,
        Difficulty.hard: 4,
      });
      expect(_ascending(first), isTrue);
      final second = a.buildModule(1, route: SectionRoute.harder);
      expect(_bySection(second), {'a': 6, 'b': 6});
      expect(_mix(second), {
        Difficulty.easy: 2,
        Difficulty.medium: 4,
        Difficulty.hard: 6,
      });
      expect(_ascending(second), isTrue);
    });

    test('uneven shares still give the module its size and its mix', () {
      final bundle = _sectionedBundle({'a': 90, 'b': 90, 'c': 90, 'e': 90});
      const sat = {'a': 28.0, 'b': 26.0, 'c': 26.0, 'e': 20.0};
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(
              name: 'M1',
              domain: 'd',
              count: 27,
              minutes: 32,
              shares: sat,
            ),
            TestModule(
              name: 'M2',
              domain: 'd',
              count: 27,
              minutes: 32,
              shares: sat,
            ),
          ],
          adaptive: AdaptiveSpec(enabled: true),
        ),
        Random(7),
      );
      final module = a.buildModule(0);
      expect(module, hasLength(27));
      expect(_bySection(module), {'a': 8, 'b': 7, 'c': 7, 'e': 5});
      expect(_mix(module), {
        Difficulty.easy: 9,
        Difficulty.medium: 9,
        Difficulty.hard: 9,
      });
      expect(_ascending(module), isTrue);
    });

    test('a share may name a skill instead of a section', () {
      final bundle = _sectionedBundle({'a': 100, 'b': 100, 'c': 100});
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(
              name: 'M',
              domain: 'd',
              count: 20,
              minutes: 20,
              shares: {'ka': 1.0, 'kb': 3.0},
            ),
          ],
        ),
        Random(3),
      );
      expect(_bySection(a.buildModule(0)), {'a': 5, 'b': 15});
    });

    test('shares are read from exam.yaml', () {
      final m = TestModule.fromJson({
        'name': 'M',
        'domain': 'd',
        'count': 10,
        'minutes': 10,
        'shares': {'a': 35, 'b': 15.5},
      });
      expect(m.shares, {'a': 35.0, 'b': 15.5});
      expect(TestModule.fromJson({'domain': 'd'}).shares, isEmpty);
    });
  });

  group('questions kept for the harder module (quotas)', () {
    // Ten hard questions a section carry the tag "top", beside 60 plain ones.
    Question top(String section, int i) => Question.fromJson({
      'question_id': '$section-top-$i',
      'exam_id': 'x',
      'domain': 'd',
      'section': section,
      'skill': 'k$section',
      'lesson_id': 'l',
      'difficulty': 'hard',
      'question_type': 'multiple_choice',
      'estimated_time_seconds': 30,
      'prompt': 'p',
      'explanation': 'e',
      'tags': ['top'],
      'choices': [
        {'id': 'A', 'text': 'a', 'rationale': 'r'},
        {'id': 'B', 'text': 'b', 'rationale': 'r'},
      ],
      'correct_choice': 'A',
    });
    List<Question> pool({int plain = 60}) => [
      ..._sectionedBundle({'a': plain, 'b': plain}).questions,
      for (var i = 0; i < 10; i++) ...[top('a', i), top('b', i)],
    ];
    TimedTestPlan plan(
      int quota, {
      Map<String, double> shares = const {'a': 1, 'b': 1},
    }) => TimedTestPlan(
      modules: [
        TestModule(
          name: 'M1',
          domain: 'd',
          count: 12,
          minutes: 20,
          shares: shares,
        ),
        TestModule(
          name: 'M2',
          domain: 'd',
          count: 12,
          minutes: 20,
          shares: shares,
          quotas: [TagQuota(tag: 'top', count: quota)],
        ),
      ],
      adaptive: const AdaptiveSpec(enabled: true),
    );
    bool isTop(Question q) => q.tags.contains('top');
    const harderMix = {
      Difficulty.easy: 2,
      Difficulty.medium: 4,
      Difficulty.hard: 6,
    };

    test('the harder module takes them, spread over the sections', () {
      for (var seed = 0; seed < 10; seed++) {
        final a = TestAssembler(pool(), plan(4), Random(seed));
        final first = a.buildModule(0);
        expect(first, hasLength(12));
        expect(first.any(isTop), isFalse);
        expect(_bySection(first), {'a': 6, 'b': 6});
        final second = a.buildModule(1, route: SectionRoute.harder);
        expect(_bySection(second), {'a': 6, 'b': 6});
        expect(_mix(second), harderMix);
        expect(_ascending(second), isTrue);
        expect(_bySection(second.where(isTop).toList()), {'a': 2, 'b': 2});
      }
    });

    test('uneven shares divide them unevenly', () {
      const shares = {'a': 3.0, 'b': 1.0};
      final a = TestAssembler(pool(), plan(4, shares: shares), Random(1));
      a.buildModule(0);
      final second = a.buildModule(1, route: SectionRoute.harder);
      expect(_bySection(second), {'a': 9, 'b': 3});
      expect(_mix(second), harderMix);
      expect(_bySection(second.where(isTop).toList()), {'a': 3, 'b': 1});
    });

    test('the quota is a limit, and never more than the hard places', () {
      final a = TestAssembler(pool(), plan(40), Random(2));
      a.buildModule(0);
      final second = a.buildModule(1, route: SectionRoute.harder);
      expect(second.where(isTop), hasLength(6));
      expect(_mix(second), harderMix);
      expect(_bySection(second), {'a': 6, 'b': 6});
    });

    test('without shares the module is one section', () {
      final a = TestAssembler(pool(), plan(4, shares: const {}), Random(2));
      expect(a.buildModule(0).any(isTop), isFalse);
      final second = a.buildModule(1, route: SectionRoute.harder);
      expect(second.where(isTop), hasLength(4));
      expect(_mix(second), harderMix);
      expect(second.map((q) => q.id).toSet(), hasLength(12));
    });

    test('the easier module has none', () {
      final a = TestAssembler(pool(), plan(4), Random(3));
      a.buildModule(0);
      final second = a.buildModule(1, route: SectionRoute.easier);
      expect(second, hasLength(12));
      expect(second.any(isTop), isFalse);
    });

    test('they fill a module whose pool has run out', () {
      final a = TestAssembler(pool(plain: 6), plan(4), Random(4));
      expect(a.buildModule(0).any(isTop), isFalse); // the twelve plain ones
      final second = a.buildModule(1, route: SectionRoute.easier);
      expect(second, hasLength(12));
      expect(second.every(isTop), isTrue);
      expect(_bySection(second), {'a': 6, 'b': 6});
    });

    test('a plan without quotas treats a tagged question like any other', () {
      final a = TestAssembler(
        [for (var i = 0; i < 10; i++) top('a', i)],
        const TimedTestPlan(
          modules: [
            TestModule(name: 'M1', domain: 'd', count: 5, minutes: 5),
            TestModule(name: 'M2', domain: 'd', count: 5, minutes: 5),
          ],
          adaptive: AdaptiveSpec(enabled: true),
        ),
        Random(5),
      );
      expect(a.buildModule(0), hasLength(5));
      expect(a.buildModule(1, route: SectionRoute.harder), hasLength(5));
    });
  });

  group('linear plans (ACT) deal at random per domain', () {
    test('deals distinct questions into each module by domain', () {
      final bundle = _bundle({'math': 60, 'reading_writing': 60});
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(modules: _satModules), // adaptive off
        Random(1),
      );
      final dealt = [for (var i = 0; i < 4; i++) a.buildModule(i)];
      expect(dealt.map((m) => m.length).toList(), [27, 27, 22, 22]);
      expect(dealt[0].every((q) => q.domain == 'reading_writing'), isTrue);
      expect(dealt[2].every((q) => q.domain == 'math'), isTrue);
      final ids = dealt.expand((m) => m).map((q) => q.id).toList();
      expect(ids.toSet().length, ids.length, reason: 'no repeats');
    });

    test('a short domain yields shorter (then empty) modules; an absent '
        'domain is dropped from the plan', () {
      final bundle = _bundle({'math': 30, 'english': 5});
      final a = TestAssembler(
        bundle.questions,
        const TimedTestPlan(
          modules: [
            TestModule(name: 'E1', domain: 'english', count: 50, minutes: 35),
            TestModule(name: 'E2', domain: 'english', count: 50, minutes: 35),
            TestModule(name: 'M', domain: 'math', count: 45, minutes: 50),
            TestModule(name: 'S', domain: 'science', count: 40, minutes: 40),
          ],
        ),
        Random(2),
      );
      expect(a.plan.modules.map((m) => m.name), ['E1', 'E2', 'M']);
      final dealt = [for (var i = 0; i < 3; i++) a.buildModule(i)];
      expect(dealt.map((m) => m.length).toList(), [5, 0, 30]);
    });
  });

  group('adaptive plan structure', () {
    test('first module of a domain routes the later one', () {
      expect(_satPlan.isRoutingModule(0), isTrue);
      expect(_satPlan.isRoutingModule(1), isFalse);
      expect(_satPlan.isRoutingModule(2), isTrue);
      expect(_satPlan.routedBy(0), isNull);
      expect(_satPlan.routedBy(1), 0);
      expect(_satPlan.routedBy(3), 2);
    });

    test('linear plans and lone modules never route', () {
      const linear = TimedTestPlan(modules: _satModules);
      expect(linear.isRoutingModule(0), isFalse);
      expect(linear.routedBy(1), isNull);
      const lone = TimedTestPlan(
        modules: [TestModule(name: 'M', domain: 'math', count: 5, minutes: 5)],
        adaptive: AdaptiveSpec(enabled: true),
      );
      expect(lone.isRoutingModule(0), isFalse);
      expect(lone.routedBy(0), isNull);
    });
  });

  group('routing threshold', () {
    const spec = AdaptiveSpec(enabled: true); // 0.6 default

    test('at or above the threshold routes harder', () {
      expect(routeFor(17, 27, spec), SectionRoute.harder); // 63%
      expect(routeFor(3, 5, spec), SectionRoute.harder); // exactly 60%
      expect(routeFor(27, 27, spec), SectionRoute.harder);
    });

    test('below the threshold routes easier', () {
      expect(routeFor(16, 27, spec), SectionRoute.easier); // 59%
      expect(routeFor(0, 27, spec), SectionRoute.easier);
      expect(routeFor(0, 0, spec), SectionRoute.easier);
    });

    test('a custom threshold moves the cut', () {
      const strict = AdaptiveSpec(enabled: true, routeThreshold: 0.8);
      expect(routeFor(17, 27, strict), SectionRoute.easier);
      expect(routeFor(22, 27, strict), SectionRoute.harder);
    });
  });

  group('adaptive module assembly', () {
    final bundle = _bundle({'reading_writing': 300, 'math': 300});

    test('module 1 is an even mix, ordered easy to hard', () {
      final a = TestAssembler(bundle.questions, _satPlan, Random(3));
      final m1 = a.buildModule(0);
      expect(m1.length, 27);
      expect(_mix(m1), {
        Difficulty.easy: 9,
        Difficulty.medium: 9,
        Difficulty.hard: 9,
      });
      expect(_ascending(m1), isTrue);
    });

    test('the harder module 2 leans hard; the easier one leans easy', () {
      final a = TestAssembler(bundle.questions, _satPlan, Random(4));
      a.buildModule(0);
      final hard = a.buildModule(1, route: SectionRoute.harder);
      expect(_mix(hard), {
        Difficulty.easy: 4,
        Difficulty.medium: 9,
        Difficulty.hard: 14,
      });
      final b = TestAssembler(bundle.questions, _satPlan, Random(4));
      b.buildModule(0);
      final easy = b.buildModule(1, route: SectionRoute.easier);
      expect(_mix(easy), {
        Difficulty.easy: 14,
        Difficulty.medium: 9,
        Difficulty.hard: 4,
      });
      expect(_ascending(hard) && _ascending(easy), isTrue);
    });

    test('mix allocation always sums to the module size', () {
      for (final mix in [
        DifficultyMix.routing,
        DifficultyMix.harder,
        DifficultyMix.easier,
      ]) {
        for (var n = 0; n <= 40; n++) {
          expect(mix.allocate(n).fold(0, (s, c) => s + c), n);
        }
      }
    });

    test('a dry difficulty bucket is filled from the nearest one', () {
      final easyOnly = _bundle({'math': 100}, only: 'easy');
      const plan = TimedTestPlan(
        modules: [
          TestModule(name: 'M1', domain: 'math', count: 10, minutes: 5),
          TestModule(name: 'M2', domain: 'math', count: 10, minutes: 5),
        ],
        adaptive: AdaptiveSpec(enabled: true),
      );
      final a = TestAssembler(easyOnly.questions, plan, Random(5));
      expect(a.buildModule(0).length, 10);
      expect(a.buildModule(1, route: SectionRoute.harder).length, 10);
    });

    test('is deterministic for a given seed and differs across seeds', () {
      List<String> run(int seed, SectionRoute route) {
        final a = TestAssembler(bundle.questions, _satPlan, Random(seed));
        return [
          ...a.buildModule(0),
          ...a.buildModule(1, route: route),
          ...a.buildModule(2),
          ...a.buildModule(3, route: route),
        ].map((q) => q.id).toList();
      }

      final first = run(7, SectionRoute.harder);
      expect(run(7, SectionRoute.harder), first);
      expect(first.toSet().length, first.length, reason: 'no repeats');
      expect(run(8, SectionRoute.harder), isNot(first));
      expect(run(7, SectionRoute.easier), isNot(first));
    });
  });

  group('TimedTestReport', () {
    test('scores each section on its route and sums the SAT total', () {
      final bundle = _bundle({'reading_writing': 10, 'math': 10});
      final rw = bundle.questions.where((q) => q.domain == 'reading_writing');
      final math = bundle.questions.where((q) => q.domain == 'math');
      final report = TimedTestReport.score(
        modules: [rw.toList(), math.toList()],
        answers: {
          for (final q in rw) q.id: 'A', // all right
          for (final q in math.take(5)) q.id: 'A', // half right
          for (final q in math.skip(5).take(2)) q.id: 'B', // wrong
        },
        routes: {
          'reading_writing': SectionRoute.harder,
          'math': SectionRoute.easier,
        },
        scoring: const ExamScoring(ScoringSpec(scale: ScoreScale.sat1600)),
        domainOrder: const ['reading_writing', 'math'],
      );
      expect(report.domains, ['reading_writing', 'math']);
      final rwResult = report.sections.first;
      final mathResult = report.sections.last;
      expect((rwResult.correct, rwResult.total), (10, 10));
      expect(rwResult.score, 800);
      expect((mathResult.correct, mathResult.total), (5, 10));
      expect(mathResult.route, SectionRoute.easier);
      expect(mathResult.score, 430);
      expect(report.composite, 1230);
    });
  });
}
