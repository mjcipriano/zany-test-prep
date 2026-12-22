import 'dart:math';

import '../models/difficulty.dart';
import '../models/exam.dart';
import '../models/question.dart';
import 'answer_checker.dart';
import 'scoring.dart';

/// Relative share of easy/medium/hard questions in a module.
class DifficultyMix {
  const DifficultyMix(this.easy, this.medium, this.hard, this.fillOrder);

  final double easy;
  final double medium;
  final double hard;

  /// Where to borrow from (nearest first) when a difficulty bucket runs dry.
  final List<Difficulty> fillOrder;

  double weight(Difficulty d) => switch (d) {
    Difficulty.easy => easy,
    Difficulty.medium => medium,
    Difficulty.hard => hard,
  };

  /// Module 1 of an adaptive section: an even spread, so it can tell a
  /// struggling student from a strong one.
  static const routing = DifficultyMix(1, 1, 1, [
    Difficulty.medium,
    Difficulty.easy,
    Difficulty.hard,
  ]);

  /// The harder module 2: mostly medium/hard.
  static const harder = DifficultyMix(0.15, 0.35, 0.50, [
    Difficulty.hard,
    Difficulty.medium,
    Difficulty.easy,
  ]);

  /// The easier module 2: mostly easy/medium.
  static const easier = DifficultyMix(0.50, 0.35, 0.15, [
    Difficulty.easy,
    Difficulty.medium,
    Difficulty.hard,
  ]);

  /// Splits [n] questions across easy/medium/hard by largest remainder, so
  /// the counts always sum to [n] and are deterministic.
  List<int> allocate(int n) {
    final w = [for (final d in Difficulty.values) weight(d)];
    final sum = w.fold(0.0, (s, x) => s + x);
    if (n <= 0 || sum <= 0) return [0, 0, 0];
    final exact = [for (final x in w) n * x / sum];
    final counts = [for (final e in exact) e.floor()];
    var left = n - counts.fold(0, (s, c) => s + c);
    final order = [0, 1, 2]
      ..sort((a, b) {
        final c = (exact[b] - counts[b]).compareTo(exact[a] - counts[a]);
        return c != 0 ? c : a.compareTo(b);
      });
    for (final i in order) {
      if (left-- <= 0) break;
      counts[i]++;
    }
    return counts;
  }
}

/// The route a section takes after its routing module: [SectionRoute.harder]
/// when at least [spec.routeThreshold] of the routing module was answered
/// correctly, [SectionRoute.easier] otherwise (including an empty module).
SectionRoute routeFor(int correct, int total, AdaptiveSpec spec) {
  if (total <= 0) return SectionRoute.easier;
  return correct / total >= spec.routeThreshold
      ? SectionRoute.harder
      : SectionRoute.easier;
}

/// Builds the modules of a full-length timed test from a question pool.
///
/// Linear modules (ACT, or any non-adaptive plan) draw at random from their
/// domain, exactly as before. On an adaptive plan the routing module draws an
/// even difficulty mix and each later module of that domain is assembled only
/// once its route is known ([buildModule] with `route:`), from the harder or
/// easier mix. Adaptive modules are ordered easy → hard, like the real test.
///
/// Long passage sets (questions sharing a `passage-set:` tag) are dealt whole
/// and first, in their authored order, into linear modules, so the ACT Reading
/// module is built like the real one: four passages with nine questions each.
/// Sets that do not fit the remaining room are left for later modules; single
/// questions fill the rest. Adaptive (difficulty-mixed) modules use singles
/// only, since a set spans several difficulties.
///
/// A module that sets `shares` is dealt in those proportions by section (the
/// official weights of the units or content domains), so a practice test is
/// balanced like the real one however many questions each section has in
/// the pool. A share may name a skill instead of a section, to divide a
/// section among its skills. A share that runs short is made up from the
/// rest of the domain.
///
/// All randomness comes from the injected [Random] (shuffled once, up front),
/// so the same seed, pool and routes always produce the same test. No
/// question is used twice in one test; a module is simply shorter when its
/// domain runs out.
class TestAssembler {
  /// [seen] holds the ids of questions the student has already answered. It
  /// only orders passage sets: a set with no seen question is dealt before
  /// one the student has met, so a new test brings new passages while any are
  /// left.
  TestAssembler(
    Iterable<Question> questions,
    TimedTestPlan plan,
    Random rng, {
    Set<String> seen = const {},
  }) : _rng = rng {
    final sets = <String, Map<String, List<Question>>>{};
    for (final q in questions) {
      final setId = q.passageSetId;
      if (setId == null) {
        _pool.putIfAbsent(q.domain, () => []).add(q);
      } else {
        sets
            .putIfAbsent(q.domain, () => {})
            .putIfAbsent(setId, () => [])
            .add(q);
      }
    }
    for (final list in _pool.values) {
      list.shuffle(rng);
    }
    for (final e in sets.entries) {
      final all = e.value.values.toList()..shuffle(rng);
      bool met(List<Question> group) => group.any((q) => seen.contains(q.id));
      _sets[e.key] = [...all.where((g) => !met(g)), ...all.where(met)];
    }
    // Drop modules whose domain has no questions at all (domain absent).
    bool has(String d) =>
        (_pool[d]?.isNotEmpty ?? false) || (_sets[d]?.isNotEmpty ?? false);
    this.plan = plan.only([
      for (var i = 0; i < plan.modules.length; i++)
        if (has(plan.modules[i].domain)) i,
    ]);
  }

  final Random _rng;
  final Map<String, List<Question>> _pool = {};
  final Map<String, List<List<Question>>> _sets = {};
  final Set<String> _used = {};

  /// The plan actually being taken (modules for absent domains removed).
  late final TimedTestPlan plan;

  /// Questions for module [index] of [plan]. [route] is required (and only
  /// used) for a routed module; see [TimedTestPlan.routedBy].
  List<Question> buildModule(
    int index, {
    SectionRoute route = SectionRoute.linear,
  }) {
    final m = plan.modules[index];
    final src = _pool[m.domain] ?? const <Question>[];
    final DifficultyMix? mix;
    if (plan.isRoutingModule(index)) {
      mix = DifficultyMix.routing;
    } else if (plan.routedBy(index) != null) {
      mix = switch (route) {
        SectionRoute.harder => DifficultyMix.harder,
        SectionRoute.easier => DifficultyMix.easier,
        SectionRoute.linear => DifficultyMix.routing,
      };
    } else {
      mix = null;
    }

    final targets = _targets(m);
    final picked = <Question>[];
    void take(Iterable<Question> from, int n) {
      var left = n;
      for (final q in from) {
        if (left <= 0) break;
        if (_used.add(q.id)) {
          picked.add(q);
          left--;
        }
      }
    }

    if (mix == null) {
      final queue = _sets[m.domain] ?? <List<Question>>[];
      if (m.sets.isEmpty) {
        for (var i = 0; i < queue.length && picked.length < m.count;) {
          if (queue[i].length <= m.count - picked.length) {
            final set = queue.removeAt(i);
            _used.addAll(set.map((q) => q.id));
            picked.addAll(set);
          } else {
            i++;
          }
        }
      } else {
        for (final rule in m.sets) {
          var left = rule.count;
          for (var i = 0; i < queue.length && left > 0;) {
            final set = queue[i];
            final size = min(rule.size ?? set.length, set.length);
            final fits = rule.tag == null || set.first.tags.contains(rule.tag);
            if (fits && size <= m.count - picked.length) {
              queue.removeAt(i);
              // a trimmed set is still spent: its text is not shown twice
              _used.addAll(set.map((q) => q.id));
              picked.addAll(_trim(set, size));
              left--;
            } else {
              i++;
            }
          }
        }
      }
      // Questions set aside by tag are shown last but chosen before the open
      // ones, so that they count toward their sections' shares.
      final setAside = <Question>[];
      int have(String key) =>
          picked.where((q) => _within(q, key)).length +
          setAside.where((q) => _within(q, key)).length;
      int room() => m.count - picked.length - setAside.length;
      for (final quota in m.quotas) {
        final tagged = [
          for (final q in src)
            if (q.tags.contains(quota.tag) && !_used.contains(q.id)) q,
        ];
        for (var n = 0; n < quota.count && room() > 0; n++) {
          if (tagged.isEmpty) break;
          final next = _neediest(tagged, targets, have, setAside);
          tagged.remove(next);
          _used.add(next.id);
          setAside.add(next);
        }
      }
      final quotaTags = {for (final q in m.quotas) q.tag};
      final open = src.where((q) => !q.tags.any(quotaTags.contains));
      final from = picked.length;
      // Each section up to its share first (sets already dealt count).
      for (final e in targets.entries) {
        final need = min(e.value - have(e.key), room());
        take(open.where((q) => _within(q, e.key)), need);
      }
      take(open, room());
      if (targets.isNotEmpty) {
        // Dealt section by section; shown mixed, as on the test.
        final singles = picked.sublist(from)..shuffle(_rng);
        picked.replaceRange(from, picked.length, singles);
      }
      picked.addAll(setAside);
      take(src, m.count - picked.length);
      return picked;
    }
    Iterable<Question> of(Difficulty d) => src.where((q) => q.difficulty == d);
    // Each section gets its share, in this module's difficulty mix; a
    // section short of one difficulty borrows from its nearest.
    final want = mix.allocate(m.count);
    final split = {
      for (final e in targets.entries) e.key: mix.allocate(e.value),
    };
    // Rounding section by section drifts from the module's mix: move single
    // questions between difficulties, inside a section, until it agrees.
    for (var i = 0; i < m.count && split.isNotEmpty; i++) {
      int total(int d) => split.values.fold(0, (s, v) => s + v[d]);
      final over = [0, 1, 2].where((d) => total(d) > want[d]).toList();
      final under = [0, 1, 2].where((d) => total(d) < want[d]).toList();
      if (over.isEmpty || under.isEmpty) break;
      final o = over.first;
      final from = split.values.reduce((a, b) => a[o] >= b[o] ? a : b);
      from[o]--;
      from[under.first]++;
    }
    for (final e in targets.entries) {
      final before = picked.length;
      for (final d in Difficulty.values) {
        final n = split[e.key]![d.index];
        take(of(d).where((q) => _within(q, e.key)), n);
      }
      for (final d in mix.fillOrder) {
        final need = e.value - (picked.length - before);
        take(of(d).where((q) => _within(q, e.key)), need);
      }
    }
    for (final d in Difficulty.values) {
      final have = picked.where((q) => q.difficulty == d).length;
      final room = m.count - picked.length;
      take(of(d), min(want[d.index] - have, room));
    }
    // Borrow from the nearest difficulty if a bucket ran dry.
    for (final d in mix.fillOrder) {
      take(of(d), m.count - picked.length);
    }
    if (targets.isNotEmpty) picked.shuffle(_rng);
    return [
      for (final d in Difficulty.values)
        ...picked.where((q) => q.difficulty == d),
    ];
  }

  /// Whether [q] counts toward the share named [key]: a section's id or,
  /// for finer control inside a section, a skill's.
  static bool _within(Question q, String key) =>
      q.section == key || q.skill == key;

  /// The first of [from] whose section is furthest short of its target, as a
  /// share of that target. A question worded like one of [chosen] comes last.
  static Question _neediest(
    List<Question> from,
    Map<String, int> targets,
    int Function(String key) have,
    List<Question> chosen,
  ) {
    final short = {
      for (final e in targets.entries)
        e.key: e.value == 0 ? 0.0 : 1 - have(e.key) / e.value,
    };
    final asked = {for (final q in chosen) q.prompt};
    var best = from.first;
    var bestScore = double.negativeInfinity;
    for (final q in from) {
      var score = asked.contains(q.prompt) ? -10.0 : 0.0;
      for (final e in short.entries) {
        if (_within(q, e.key)) score += e.value;
      }
      if (score > bestScore) {
        best = q;
        bestScore = score;
      }
    }
    return best;
  }

  /// How many of [m]'s questions each section gets when the module sets
  /// `shares`: its count split in those proportions by largest remainder.
  Map<String, int> _targets(TestModule m) {
    final keys = m.shares.keys.toList();
    final sum = m.shares.values.fold(0.0, (s, x) => s + x);
    if (keys.isEmpty || sum <= 0) return const {};
    final exact = [for (final k in keys) m.count * m.shares[k]! / sum];
    final counts = [for (final e in exact) e.floor()];
    var left = m.count - counts.fold(0, (s, c) => s + c);
    final order = [for (var i = 0; i < keys.length; i++) i]
      ..sort((a, b) {
        final c = (exact[b] - counts[b]).compareTo(exact[a] - counts[a]);
        return c != 0 ? c : a.compareTo(b);
      });
    for (final i in order) {
      if (left-- <= 0) break;
      counts[i]++;
    }
    return {for (var i = 0; i < keys.length; i++) keys[i]: counts[i]};
  }

  /// [size] questions of a set, in their authored order; which ones are left
  /// out changes from test to test.
  List<Question> _trim(List<Question> set, int size) {
    if (size >= set.length) return set;
    final order = [for (var i = 0; i < set.length; i++) i]..shuffle(_rng);
    final keep = order.take(size).toList()..sort();
    return [for (final i in keep) set[i]];
  }
}

/// One section's line on the results screen.
class SectionResult {
  const SectionResult({
    required this.domain,
    required this.correct,
    required this.total,
    required this.route,
    required this.score,
  });

  final String domain;
  final int correct;
  final int total;
  final SectionRoute route;
  final int score;
}

/// Scored outcome of a finished timed test.
class TimedTestReport {
  const TimedTestReport({required this.sections, required this.composite});

  final List<SectionResult> sections;
  final int composite;

  List<String> get domains => [for (final s in sections) s.domain];

  /// Scores every answered module. [domainOrder] fixes the section order;
  /// domains with no questions are left out. [routes] maps domain → route
  /// (missing = linear).
  factory TimedTestReport.score({
    required List<List<Question>> modules,
    required Map<String, String> answers,
    required Map<String, SectionRoute> routes,
    required ExamScoring scoring,
    required List<String> domainOrder,
  }) {
    final correct = <String, int>{};
    final total = <String, int>{};
    for (final q in modules.expand((m) => m)) {
      total[q.domain] = (total[q.domain] ?? 0) + 1;
      if (isAnsweredCorrectly(q, answers[q.id])) {
        correct[q.domain] = (correct[q.domain] ?? 0) + 1;
      }
    }
    final order = [
      ...domainOrder,
      ...total.keys.where((d) => !domainOrder.contains(d)),
    ];
    final sections = [
      for (final d in order)
        if ((total[d] ?? 0) > 0)
          () {
            final route = routes[d] ?? SectionRoute.linear;
            final c = correct[d] ?? 0;
            return SectionResult(
              domain: d,
              correct: c,
              total: total[d]!,
              route: route,
              score: scoring.sectionScore(c, total[d]!, route: route),
            );
          }(),
    ];
    return TimedTestReport(
      sections: sections,
      composite: scoring.composite({
        for (final s in sections) s.domain: s.score,
      }),
    );
  }
}

const _checker = AnswerChecker();

/// Whether [answer] (a choice id, or produced text for grid-ins) is correct.
bool isAnsweredCorrectly(Question q, String? answer) =>
    answer != null &&
    _checker.isCorrect(
      q,
      choiceId: q.type.isStudentProduced ? null : answer,
      produced: q.type.isStudentProduced ? answer : null,
    );

/// Deals every module of a linear (non-adaptive) [modules] list from
/// [questions] in one go — [TestAssembler] with adaptivity off. Used for the
/// ACT and by tests; passage sets are dealt whole (see [TestAssembler]).
List<List<Question>> dealLinearModules(
  Iterable<Question> questions,
  List<TestModule> modules,
  Random rng,
) {
  final plan = TimedTestPlan(
    modules: modules,
    adaptive: const AdaptiveSpec(enabled: false),
  );
  final assembler = TestAssembler(questions, plan, rng);
  // Modules for absent domains were dropped from assembler.plan; keep the
  // caller's indexing by returning an empty module for them.
  final out = <List<Question>>[];
  var j = 0;
  for (final m in modules) {
    if (j < assembler.plan.modules.length &&
        identical(assembler.plan.modules[j], m)) {
      out.add(assembler.buildModule(j));
      j++;
    } else {
      out.add(const []);
    }
  }
  return out;
}
