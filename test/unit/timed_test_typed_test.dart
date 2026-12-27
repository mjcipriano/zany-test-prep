import 'dart:math';

import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/difficulty.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/domain/services/scoring.dart';
import 'package:zany_test_prep/domain/services/timed_test.dart';

import '../helpers/adaptive_fixtures.dart';

bool _typed(Question q) => q.type.isStudentProduced;

Question _question(
  String id,
  String section,
  String difficulty, {
  bool typed = false,
  List<String> tags = const [],
}) => Question.fromJson({
  'question_id': id,
  'exam_id': 'x',
  'domain': 'd',
  'section': section,
  'skill': 'k$section',
  'lesson_id': 'l',
  'difficulty': difficulty,
  'question_type': typed ? 'student_produced' : 'multiple_choice',
  'estimated_time_seconds': 30,
  'prompt': id,
  'explanation': 'e',
  'tags': tags,
  if (typed)
    'answer': {
      'type': 'numeric',
      'value': 1,
      'accepted': ['1'],
    }
  else ...{
    'choices': [
      {'id': 'A', 'text': 'a', 'rationale': 'r'},
      {'id': 'B', 'text': 'b', 'rationale': 'r'},
    ],
    'correct_choice': 'A',
  },
});

/// Sections a and b, each with [typed] typed and [options] other questions at
/// every difficulty.
List<Question> _pool({int typed = 6, int options = 20}) => [
  for (final s in ['a', 'b'])
    for (final d in ['easy', 'medium', 'hard']) ...[
      for (var i = 0; i < typed; i++) _question('$s-$d-t$i', s, d, typed: true),
      for (var i = 0; i < options; i++) _question('$s-$d-o$i', s, d),
    ],
];

TimedTestPlan _plan({List<TagQuota> quotas = const []}) => TimedTestPlan(
  modules: [
    const TestModule(
      name: 'M1',
      domain: 'd',
      count: 12,
      minutes: 20,
      shares: {'a': 2, 'b': 1},
      typed: {'a': 2, 'b': 1},
    ),
    TestModule(
      name: 'M2',
      domain: 'd',
      count: 12,
      minutes: 20,
      shares: const {'a': 2, 'b': 1},
      typed: const {'a': 1, 'b': 2},
      quotas: quotas,
    ),
  ],
  adaptive: const AdaptiveSpec(enabled: true),
);

int _count(Iterable<Question> qs, String key) =>
    qs.where((q) => q.section == key).length;

Map<Difficulty, int> _mix(Iterable<Question> qs) => {
  for (final d in Difficulty.values)
    d: qs.where((q) => q.difficulty == d).length,
};

/// The typed questions the official table allows each domain, scaled from the
/// 40 scored questions to the 44 a student sees, and what a test here holds
/// (docs/fact-checks/v320-typed.md).
const _official = {
  'sat': [
    {
      'algebra': 2,
      'advanced_math': 1,
      'problem_solving_data': 1,
      'geometry_trigonometry': 1,
    },
    {
      'algebra': 2,
      'advanced_math': 2,
      'problem_solving_data': 1,
      'geometry_trigonometry': 1,
    },
  ],
  'psat': [
    {
      'algebra': 2,
      'advanced_math': 1,
      'problem_solving_data': 1,
      'geometry_trigonometry': 1,
    },
    {
      'algebra': 2,
      'advanced_math': 2,
      'problem_solving_data': 1,
      'geometry_trigonometry': 1,
    },
  ],
  'psat89': [
    {
      'algebra': 1,
      'advanced_math': 1,
      'problem_solving_data': 2,
      'geometry_trigonometry': 1,
    },
    {
      'algebra': 2,
      'advanced_math': 1,
      'problem_solving_data': 2,
      'geometry_trigonometry': 1,
    },
  ],
};

void main() {
  test('a module shows its parts in the order it names, easy to hard', () {
    const module = TestModule(
      name: 'M',
      domain: 'd',
      count: 12,
      minutes: 20,
      shares: {'a': 2, 'kb': 1},
      order: ['kb', 'a'],
    );
    const plan = TimedTestPlan(
      modules: [module, module],
      adaptive: AdaptiveSpec(enabled: true),
    );
    final a = TestAssembler(_pool(), plan, Random(2));
    for (final qs in [
      a.buildModule(0),
      a.buildModule(1, route: SectionRoute.harder),
    ]) {
      final ranks = [
        for (final q in qs) (q.section == 'b' ? 0 : 10) + q.difficulty.index,
      ];
      expect(ranks, [...ranks]..sort());
      expect(qs.where((q) => q.section == 'b'), hasLength(4));
    }
    final read = TestModule.fromJson(const {
      'domain': 'd',
      'order': ['kb', 'a'],
    });
    expect(read.order, ['kb', 'a']);
  });

  group('typed questions in an adaptive module', () {
    test('each section gets its number, on every route', () {
      for (final route in [SectionRoute.easier, SectionRoute.harder]) {
        for (var seed = 0; seed < 30; seed++) {
          final a = TestAssembler(_pool(), _plan(), Random(seed));
          final first = a.buildModule(0);
          final second = a.buildModule(1, route: route);
          for (final (qs, typed) in [
            (first, {'a': 2, 'b': 1}),
            (second, {'a': 1, 'b': 2}),
          ]) {
            expect(qs, hasLength(12));
            expect(_count(qs, 'a'), 8);
            expect(_count(qs, 'b'), 4);
            for (final e in typed.entries) {
              expect(_count(qs.where(_typed), e.key), e.value);
            }
          }
          expect({...first, ...second}, hasLength(24));
        }
      }
    });

    test('the difficulty mix and the order are kept', () {
      const mixes = {
        SectionRoute.easier: DifficultyMix.easier,
        SectionRoute.harder: DifficultyMix.harder,
      };
      for (final e in mixes.entries) {
        final a = TestAssembler(_pool(), _plan(), Random(3));
        expect(_mix(a.buildModule(0)).values, [4, 4, 4]);
        final second = a.buildModule(1, route: e.key);
        expect(_mix(second).values, e.value.allocate(12));
        final order = [for (final q in second) q.difficulty.index];
        expect(order, [...order]..sort());
      }
    });

    test('they are not always of one difficulty', () {
      final seen = {for (final d in Difficulty.values) d: 0};
      for (var seed = 0; seed < 60; seed++) {
        final a = TestAssembler(_pool(), _plan(), Random(seed));
        for (final q in a.buildModule(0).where(_typed)) {
          seen[q.difficulty] = seen[q.difficulty]! + 1;
        }
      }
      // 180 typed questions over three equal difficulties
      expect(seen.values.every((n) => n > 30), isTrue, reason: '$seen');
    });

    test('questions kept for the harder module count toward the number', () {
      final pool = [
        ..._pool(),
        for (final s in ['a', 'b'])
          for (var i = 0; i < 8; i++)
            _question('$s-top$i', s, 'hard', typed: true, tags: ['top']),
        for (final s in ['a', 'b'])
          for (var i = 0; i < 4; i++)
            _question('$s-topo$i', s, 'hard', tags: ['top']),
      ];
      final plan = _plan(quotas: const [TagQuota(tag: 'top', count: 4)]);
      for (var seed = 0; seed < 30; seed++) {
        final a = TestAssembler(pool, plan, Random(seed));
        a.buildModule(0);
        final qs = a.buildModule(1, route: SectionRoute.harder);
        expect(qs.where((q) => q.tags.contains('top')), hasLength(4));
        expect(_count(qs.where(_typed), 'a'), 1);
        expect(_count(qs.where(_typed), 'b'), 2);
        expect(_mix(qs).values, DifficultyMix.harder.allocate(12));
      }
    });

    test('a form that runs out is made up from the other', () {
      var a = TestAssembler(_pool(typed: 0), _plan(), Random(1));
      expect(a.buildModule(0), hasLength(12));
      expect(a.buildModule(1, route: SectionRoute.harder), hasLength(12));
      a = TestAssembler(_pool(options: 1), _plan(), Random(1));
      final all = [
        ...a.buildModule(0),
        ...a.buildModule(1, route: SectionRoute.easier),
      ];
      expect(all, hasLength(24));
      expect(_count(all, 'a'), 16);
    });

    test('without the setting they fall as the pool has them', () {
      expect(TestModule.fromJson({'domain': 'd'}).typed, isEmpty);
      expect(
        TestModule.fromJson({
          'domain': 'd',
          'typed': {'a': 2},
        }).typed,
        {'a': 2},
      );
    });
  });

  group('practice tests from the shipped questions', () {
    for (final examId in _official.keys) {
      test('$examId: 11 of 44 Math questions are typed on both routes', () {
        final bundle = realBundle(examId);
        final questions = [
          for (final q in bundle.questions)
            if (q.domain == 'math') q,
        ];
        // Modules of a domain without questions are left out of the plan.
        final plan = TestAssembler(
          questions,
          bundle.exam.timedTest,
          Random(0),
        ).plan;
        expect([for (final m in plan.modules) m.typed], _official[examId]);
        for (final route in [SectionRoute.easier, SectionRoute.harder]) {
          for (var seed = 0; seed < 50; seed++) {
            final a = TestAssembler(questions, plan, Random(seed));
            for (var i = 0; i < plan.modules.length; i++) {
              final module = plan.modules[i];
              final qs = a.buildModule(i, route: route);
              expect(qs, hasLength(22));
              for (final e in module.typed.entries) {
                expect(
                  _count(qs.where(_typed), e.key),
                  e.value,
                  reason: '$examId ${module.name} ${e.key} seed $seed',
                );
              }
              final mix = plan.isRoutingModule(i)
                  ? DifficultyMix.routing
                  : route == SectionRoute.harder
                  ? DifficultyMix.harder
                  : DifficultyMix.easier;
              expect(_mix(qs).values, mix.allocate(22));
              if (route == SectionRoute.harder) {
                for (final quota in module.quotas) {
                  expect(
                    qs.where((q) => q.tags.contains(quota.tag)),
                    hasLength(quota.count),
                  );
                }
              }
            }
          }
        }
      });
    }

    test('the ACT has no typed questions', () {
      final bundle = realBundle('act');
      expect(bundle.questions.where(_typed), isEmpty);
      expect(
        bundle.exam.timedTest.modules.every((m) => m.typed.isEmpty),
        isTrue,
      );
    });
  });
}
