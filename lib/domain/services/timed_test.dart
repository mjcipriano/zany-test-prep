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
/// easier mix. Adaptive modules are ordered easy → hard, as Math is on the
/// real test; Reading and Writing goes by domain and skill first, which a
/// module's `order` names.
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
/// rest of the domain. Where a [SetRule] deals passage sets into such a
/// module, each next set is the one that best makes up what the sections are
/// still short of, so a test built from three-question source sets (AP
/// history) stays near the unit weights.
///
/// A linear module's `quotas` ask for a number of tagged single questions. On
/// an adaptive plan the tag marks questions kept for strong students: up to
/// that many take hard places in the harder module, spread over the sections
/// by share; elsewhere a tagged question is dealt only once its section has
/// no other left.
///
/// An adaptive module's `typed` says how many questions of each share are typed
/// (student-produced): that many places of the share, drawn at random over its
/// difficulties, take a typed question and the others take one with options.
/// The shares, the difficulty mix and the quotas hold as before; a share that
/// runs out of one form is made up from the other.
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
  }) : _rng = rng,
       _seen = seen {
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
      _sets[e.key] = [...all.where((g) => !_met(g)), ...all.where(_met)];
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
  final Set<String> _seen;
  final Map<String, List<Question>> _pool = {};
  final Map<String, List<List<Question>>> _sets = {};
  final Set<String> _used = {};

  /// Whether the student has answered any question of [set] before.
  bool _met(List<Question> set) => set.any((q) => _seen.contains(q.id));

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
          int sizeOf(List<Question> set) =>
              min(rule.size ?? set.length, set.length);
          bool fits(List<Question> set) =>
              (rule.tag == null || set.first.tags.contains(rule.tag)) &&
              sizeOf(set) <= m.count - picked.length;
          for (var n = 0; n < rule.count; n++) {
            final open = queue.where(fits).toList();
            if (open.isEmpty) break;
            final set = targets.isEmpty
                ? open.first
                : _neediestSet(open, targets, picked, sizeOf);
            queue.remove(set);
            // a trimmed set is still spent: its text is not shown twice
            _used.addAll(set.map((q) => q.id));
            picked.addAll(_trim(set, sizeOf(set)));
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
    // Questions kept for the harder module (see [TagQuota]) are set apart and
    // dealt last anywhere else.
    final keptTags = {
      for (final other in plan.modules)
        if (other.domain == m.domain)
          for (final quota in other.quotas) quota.tag,
    };
    bool isKept(Question q) => q.tags.any(keptTags.contains);
    Iterable<Question> of(Difficulty d, {bool kept = false}) =>
        src.where((q) => q.difficulty == d && isKept(q) == kept);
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
    // The kept questions of a harder module take hard places, no more in a
    // section than it has.
    final wanted = <String, List<Question>>{};
    if (mix == DifficultyMix.harder && m.quotas.isNotEmpty) {
      final hardest = Difficulty.hard.index;
      final places = targets.isEmpty
          ? {'': want[hardest]}
          : {for (final e in split.entries) e.key: e.value[hardest]};
      final hard = of(Difficulty.hard, kept: true);
      wanted.addAll(_quotaPicks(m, targets, places, hard));
    }
    for (final e in targets.entries) {
      final before = picked.length;
      final first = wanted[e.key] ?? const <Question>[];
      take(first, first.length);
      final places = {
        for (final d in Difficulty.values)
          d: split[e.key]![d.index] - (d == Difficulty.hard ? first.length : 0),
      };
      if (m.typed.isEmpty) {
        for (final d in Difficulty.values) {
          take(of(d).where((q) => _within(q, e.key)), places[d]!);
        }
      } else {
        final typed = (m.typed[e.key] ?? 0) - first.where(_isTyped).length;
        // Which places take a typed question is left to chance, so that no
        // difficulty is always typed.
        final order = [
          for (final d in Difficulty.values)
            for (var i = 0; i < places[d]!; i++) d,
        ]..shuffle(_rng);
        final typedAt = order.take(max(0, typed)).toList();
        for (final d in Difficulty.values) {
          final n = typedAt.where((t) => t == d).length;
          final here = of(d).where((q) => _within(q, e.key));
          take(here.where(_isTyped), n);
          take(here.where((q) => !_isTyped(q)), places[d]! - n);
        }
        // A form that ran out at one difficulty is made up at the nearest.
        for (final d in mix.fillOrder) {
          final here = of(d).where((q) => _within(q, e.key));
          final need = e.value - (picked.length - before);
          final have = picked.skip(before).where(_isTyped).length;
          final short = max(0, (m.typed[e.key] ?? 0) - have);
          take(here.where(_isTyped), min(short, need));
        }
        for (final d in mix.fillOrder) {
          final here = of(d).where((q) => _within(q, e.key));
          final need = e.value - (picked.length - before);
          take(here.where((q) => !_isTyped(q)), need);
        }
      }
      for (final kept in [false, if (keptTags.isNotEmpty) true]) {
        for (final d in mix.fillOrder) {
          final need = e.value - (picked.length - before);
          take(of(d, kept: kept).where((q) => _within(q, e.key)), need);
        }
      }
    }
    final anywhere = wanted[''] ?? const <Question>[];
    take(anywhere, anywhere.length);
    for (final d in Difficulty.values) {
      final have = picked.where((q) => q.difficulty == d).length;
      final room = m.count - picked.length;
      take(of(d), min(want[d.index] - have, room));
    }
    // Borrow from the nearest difficulty if a bucket ran dry.
    for (final kept in [false, if (keptTags.isNotEmpty) true]) {
      for (final d in mix.fillOrder) {
        take(of(d, kept: kept), m.count - picked.length);
      }
    }
    if (targets.isNotEmpty || wanted.isNotEmpty) picked.shuffle(_rng);
    int placeOf(Question q) {
      final i = m.order.indexWhere((key) => _within(q, key));
      return i < 0 ? m.order.length : i;
    }

    return [
      for (var place = 0; place <= m.order.length; place++)
        for (final d in Difficulty.values)
          ...picked.where((q) => q.difficulty == d && placeOf(q) == place),
    ];
  }

  /// Whether [q] counts toward the share named [key]: a section's id or,
  /// for finer control inside a section, a skill's.
  static bool _within(Question q, String key) =>
      q.section == key || q.skill == key;

  static bool _isTyped(Question q) => q.type.isStudentProduced;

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

  /// The set that takes the module closest to its [targets] after what has
  /// been [picked]: the one whose questions fall in the sections furthest
  /// short of theirs. Any set within a question of the best will do, and the
  /// first of those in [open] (which is shuffled) is taken, so that the best
  /// fit is not dealt into every test. Sets the student has met are left
  /// until no new one fits.
  List<Question> _neediestSet(
    List<List<Question>> open,
    Map<String, int> targets,
    List<Question> picked,
    int Function(List<Question> set) sizeOf,
  ) {
    final fresh = open.where((set) => !_met(set)).toList();
    final from = fresh.isEmpty ? open : fresh;
    final short = {
      for (final e in targets.entries)
        e.key: e.value - picked.where((q) => _within(q, e.key)).length,
    };
    // How much the set shrinks the shortfalls, per question dealt (half the
    // fall in the sum of their squares, so overshooting counts against it).
    double gain(List<Question> set) {
      final size = sizeOf(set);
      var sum = 0.0;
      for (final e in short.entries) {
        final inside = set.where((q) => _within(q, e.key)).length;
        final n = inside * size / set.length;
        sum += n * e.value - n * n / 2;
      }
      return sum / size;
    }

    final gains = [for (final set in from) gain(set)];
    final best = gains.reduce(max);
    return from[gains.indexWhere((g) => g > best - 1)];
  }

  /// Which of [hard], the kept hard questions, go into a harder module: up to
  /// each quota's count, shared over the sections like the module itself, and
  /// never more in a section than its [places] for hard questions. A section
  /// without enough of them leaves its part to the others. Without [targets]
  /// the module is one section, named ''. No section gets more typed questions
  /// than the module's `typed` gives it.
  Map<String, List<Question>> _quotaPicks(
    TestModule m,
    Map<String, int> targets,
    Map<String, int> places,
    Iterable<Question> hard,
  ) {
    final out = {for (final key in places.keys) key: <Question>[]};
    bool inside(Question q, String key) =>
        (key.isEmpty || _within(q, key)) &&
        (m.typed.isEmpty ||
            !_isTyped(q) ||
            out[key]!.where(_isTyped).length < (m.typed[key] ?? 0));
    for (final quota in m.quotas) {
      final left = [
        for (final q in hard)
          if (q.tags.contains(quota.tag) && !_used.contains(q.id))
            if (!out.values.any((picks) => picks.contains(q))) q,
      ];
      final given = {for (final key in places.keys) key: 0};
      for (var n = 0; n < quota.count; n++) {
        String? next;
        var most = double.negativeInfinity;
        for (final key in places.keys) {
          if (out[key]!.length >= places[key]!) continue;
          if (!left.any((q) => inside(q, key))) continue;
          final share = targets.isEmpty ? 1.0 : targets[key]! / m.count;
          final short = quota.count * share - given[key]!;
          if (short > most) {
            next = key;
            most = short;
          }
        }
        if (next == null) break;
        final section = next;
        final q = left.firstWhere((q) => inside(q, section));
        left.remove(q);
        out[section]!.add(q);
        given[section] = given[section]! + 1;
      }
    }
    return out;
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
