import 'safe_json.dart';

/// Top-level exam descriptor (from exam.yaml, embedded in the content bundle).
///
/// Everything exam-specific the app needs — how a full-length timed test is
/// structured and how raw scores map to the exam's scale — lives here, so the
/// UI never hard-codes "SAT" or "ACT" shapes.
class Exam {
  const Exam({
    required this.id,
    required this.name,
    required this.displayName,
    required this.enabled,
    required this.contentVersion,
    required this.description,
    required this.domains,
    this.tagline = '',
    this.unitHeadings = false,
    this.contentFingerprint = '',
    this.timedTest = const TimedTestPlan(),
    this.scoring = const ScoringSpec(),
  });

  final String id;
  final String name;
  final String displayName;
  final bool enabled;
  final String contentVersion;
  final String description;
  final List<String> domains;

  /// One-line pitch shown in the exam picker (e.g. "Reading, Writing & Math").
  final String tagline;

  /// Whether the skill map's sections are course units to print as headings
  /// on the home path (`unit_headings` in exam.yaml; AP courses set it).
  final bool unitHeadings;

  /// Short hash of the bundle's content (written by tools/build_bundle.py).
  /// Shown next to [contentVersion] so a device's content can be identified
  /// exactly. Empty for bundles built before fingerprints existed.
  final String contentFingerprint;

  /// The full-length practice-test layout (modules, counts, minutes).
  final TimedTestPlan timedTest;

  /// How raw correct counts map onto the exam's reported scale.
  final ScoringSpec scoring;

  /// "2.1.0 · 413ec7f" (version plus a short fingerprint), or just the
  /// version when the bundle has no fingerprint.
  String get contentLabel => contentFingerprint.isEmpty
      ? contentVersion
      : '$contentVersion · ${contentFingerprint.length > 7 ? contentFingerprint.substring(0, 7) : contentFingerprint}';

  factory Exam.fromJson(Map<String, dynamic> json) {
    final domains = (json['domains'] as List? ?? const [])
        .map((e) => e.toString())
        .toList();
    final timed = json['timed_test'];
    final scoring = json['scoring'];
    final scoringSpec = scoring is Map
        ? ScoringSpec.fromJson(scoring.cast<String, dynamic>())
        : const ScoringSpec();
    return Exam(
      id: json['exam_id'] as String,
      name: json['exam_name'] as String,
      displayName:
          json['display_name'] as String? ?? json['exam_name'] as String,
      enabled: json['enabled'] as bool? ?? true,
      contentVersion: json['content_version'] as String? ?? '1.0.0',
      description: (json['description'] as String? ?? '').trim(),
      domains: domains,
      tagline: (json['tagline'] as String? ?? '').trim(),
      unitHeadings: json['unit_headings'] as bool? ?? false,
      contentFingerprint: (json['content_fingerprint'] as String? ?? '').trim(),
      timedTest: timed is Map
          ? TimedTestPlan.fromJson(
              timed.cast<String, dynamic>(),
              domains,
              // Bundles built before `timed_test.adaptive` existed: the SAT
              // scale implies the Digital SAT's multistage design.
              defaultAdaptive: scoringSpec.scale == ScoreScale.sat1600
                  ? const AdaptiveSpec(enabled: true)
                  : const AdaptiveSpec(),
            )
          : TimedTestPlan.defaultFor(domains),
      scoring: scoringSpec,
    );
  }
}

/// A lightweight exam summary (from assets/content/exams.json) used by the
/// onboarding picker and settings without loading a full bundle.
class ExamInfo {
  const ExamInfo({
    required this.id,
    required this.name,
    required this.displayName,
    this.tagline = '',
    this.group = '',
  });

  final String id;
  final String name;
  final String displayName;
  final String tagline;

  /// The picker heading this exam is listed under ("AP Math & Science");
  /// empty when the exam list has no groups.
  final String group;

  /// The name as it reads after "the": "SAT" for one-word names, "AP Calc AB
  /// exam" for the rest.
  String get phrase => name.contains(' ') ? '$name exam' : name;

  /// [exams] split into runs that share a [group], in list order, for a
  /// picker that prints a heading above each run.
  static List<(String, List<ExamInfo>)> grouped(List<ExamInfo> exams) {
    final out = <(String, List<ExamInfo>)>[];
    for (final exam in exams) {
      if (out.isNotEmpty && out.last.$1 == exam.group) {
        out.last.$2.add(exam);
      } else {
        out.add((exam.group, [exam]));
      }
    }
    return out;
  }

  /// Accepts either the legacy bare id ("sat") or a descriptor object.
  factory ExamInfo.fromJson(Object? json) {
    if (json is Map) {
      final m = json.cast<String, dynamic>();
      final id = (m['id'] ?? m['exam_id'] ?? '').toString();
      final name = (m['name'] ?? m['exam_name'] ?? id.toUpperCase()).toString();
      return ExamInfo(
        id: id,
        name: name,
        displayName: (m['display_name'] ?? name).toString(),
        tagline: (m['tagline'] ?? '').toString(),
        group: (m['group'] ?? '').toString(),
      );
    }
    final id = json.toString();
    return ExamInfo(
      id: id,
      name: id.toUpperCase(),
      displayName: id.toUpperCase(),
    );
  }
}

/// One timed section/module of a full-length practice test.
/// How passage sets are dealt into a module: [count] sets whose questions
/// carry [tag] (any set when null), each cut to [size] questions (whole when
/// null). AP English Literature asks for five texts of eleven questions, at
/// least two of them poems and two prose.
class SetRule {
  const SetRule({this.tag, this.count = 1, this.size});

  final String? tag;
  final int count;
  final int? size;

  factory SetRule.fromJson(Map<String, dynamic> json) => SetRule(
    tag: json['tag'] as String?,
    count: (json['count'] as num?)?.toInt() ?? 1,
    size: (json['size'] as num?)?.toInt(),
  );
}

/// A fixed number of single questions carrying [tag], placed at the end of a
/// module (AP Computer Science Principles ends with eight two-answer items).
///
/// On an adaptive plan it means something else: [count] is the most questions
/// with [tag] that the harder second module takes among its hard ones, and
/// tagged questions stay out of the domain's other modules (see
/// `TestAssembler`).
class TagQuota {
  const TagQuota({required this.tag, required this.count});

  final String tag;
  final int count;

  factory TagQuota.fromJson(Map<String, dynamic> json) => TagQuota(
    tag: json['tag'].toString(),
    count: (json['count'] as num?)?.toInt() ?? 0,
  );
}

class TestModule {
  const TestModule({
    required this.name,
    required this.domain,
    required this.count,
    required this.minutes,
    this.sets = const [],
    this.quotas = const [],
    this.shares = const {},
    this.typed = const {},
    this.order = const [],
  });

  final String name;
  final String domain;
  final int count;
  final int minutes;

  /// Rules for the passage sets of this module, in the order they are dealt.
  /// Empty: whole sets are dealt while they fit.
  final List<SetRule> sets;

  /// Tagged single questions this module holds.
  final List<TagQuota> quotas;

  /// The official weight of each section (a unit or content domain) of
  /// this module's domain, in any unit: the module is dealt in these
  /// proportions as far as the pool allows. A key may be a skill's id
  /// instead, to divide a section among its skills. Empty: dealt as the
  /// pool falls.
  final Map<String, double> shares;

  /// How many of the questions each share gets are typed (student-produced),
  /// by the keys of [shares]; the rest have options. Empty: as they fall.
  final Map<String, int> typed;

  /// The order an adaptive module shows its questions in, as ids of sections
  /// or skills: all of the first, then all of the second, each from easy to
  /// hard. Empty: the whole module runs from easy to hard.
  final List<String> order;

  factory TestModule.fromJson(Map<String, dynamic> json) => TestModule(
    name: json['name'] as String? ?? json['domain'].toString(),
    domain: json['domain'].toString(),
    count: (json['count'] as num?)?.toInt() ?? 20,
    minutes: (json['minutes'] as num?)?.toInt() ?? 25,
    sets: [
      for (final s in (json['sets'] as List?) ?? const [])
        SetRule.fromJson((s as Map).cast<String, dynamic>()),
    ],
    quotas: [
      for (final q in (json['quotas'] as List?) ?? const [])
        TagQuota.fromJson((q as Map).cast<String, dynamic>()),
    ],
    shares: {
      for (final e in ((json['shares'] as Map?) ?? const {}).entries)
        e.key.toString(): (e.value as num).toDouble(),
    },
    typed: {
      for (final e in ((json['typed'] as Map?) ?? const {}).entries)
        e.key.toString(): (e.value as num).toInt(),
    },
    order: [for (final k in (json['order'] as List?) ?? const []) k.toString()],
  );
}

/// Multistage-adaptive settings for the timed test (Digital SAT style).
///
/// When [enabled], the first module of each domain is a *routing* module of
/// mixed difficulty; every later module of that domain is assembled after the
/// routing module is submitted, from a harder set when the routing accuracy is
/// at least [routeThreshold] and an easier set otherwise. exam.yaml:
///
/// ```yaml
/// timed_test:
///   adaptive: { route_threshold: 0.6 }   # or `adaptive: true` / `false`
/// ```
class AdaptiveSpec {
  const AdaptiveSpec({
    this.enabled = false,
    this.routeThreshold = kDefaultRouteThreshold,
  });

  /// Module-1 accuracy (0..1) needed for the harder module 2. Roughly what an
  /// above-average (~1100+) student gets right on a mixed-difficulty module.
  static const kDefaultRouteThreshold = 0.6;

  final bool enabled;
  final double routeThreshold;

  /// Accepts `true`/`false` or a map with `enabled` and `route_threshold`.
  /// Anything else yields [fallback]. The threshold is clamped to 0..1.
  factory AdaptiveSpec.fromJson(Object? json, {AdaptiveSpec? fallback}) {
    if (json is bool) return AdaptiveSpec(enabled: json);
    if (json is Map) {
      final m = json.cast<String, dynamic>();
      return AdaptiveSpec(
        enabled: asBool(m['enabled'], true),
        routeThreshold: asDouble(
          m['route_threshold'],
          kDefaultRouteThreshold,
        ).clamp(0.0, 1.0),
      );
    }
    return fallback ?? const AdaptiveSpec();
  }
}

/// The timed-test layout. [intro] is the explanatory blurb on the start page.
class TimedTestPlan {
  const TimedTestPlan({
    this.modules = const [],
    this.intro = '',
    this.adaptive = const AdaptiveSpec(),
  });

  final List<TestModule> modules;
  final String intro;

  /// Multistage routing between a domain's modules (off = linear, like ACT).
  final AdaptiveSpec adaptive;

  bool get isEmpty => modules.isEmpty;

  int get totalQuestions => modules.fold(0, (s, m) => s + m.count);
  int get totalMinutes => modules.fold(0, (s, m) => s + m.minutes);

  /// Domains in the order they first appear in the plan.
  List<String> get domains {
    final seen = <String>[];
    for (final m in modules) {
      if (!seen.contains(m.domain)) seen.add(m.domain);
    }
    return seen;
  }

  int _firstOfDomain(int i) =>
      modules.indexWhere((m) => m.domain == modules[i].domain);

  /// True when module [i] decides the route for later modules of its domain
  /// (adaptive plans only: the first of two or more modules in a domain).
  bool isRoutingModule(int i) =>
      adaptive.enabled &&
      _firstOfDomain(i) == i &&
      modules.skip(i + 1).any((m) => m.domain == modules[i].domain);

  /// The index of the routing module that module [i] is routed by, or null
  /// when [i] is not adaptive (linear plans, routing modules, lone modules).
  int? routedBy(int i) {
    if (!adaptive.enabled) return null;
    final first = _firstOfDomain(i);
    return first == i ? null : first;
  }

  /// This plan restricted to the module indices in [keep] (in order).
  TimedTestPlan only(Iterable<int> keep) => TimedTestPlan(
    modules: [for (final i in keep) modules[i]],
    intro: intro,
    adaptive: adaptive,
  );

  factory TimedTestPlan.fromJson(
    Map<String, dynamic> json,
    List<String> examDomains, {
    AdaptiveSpec defaultAdaptive = const AdaptiveSpec(),
  }) {
    final raw = json['modules'];
    final modules = raw is List
        ? raw
              .whereType<Map>()
              .map((m) => TestModule.fromJson(m.cast<String, dynamic>()))
              .toList()
        : const <TestModule>[];
    if (modules.isEmpty) return TimedTestPlan.defaultFor(examDomains);
    return TimedTestPlan(
      modules: modules,
      intro: (json['intro'] as String? ?? '').trim(),
      adaptive: AdaptiveSpec.fromJson(
        json['adaptive'],
        fallback: defaultAdaptive,
      ),
    );
  }

  /// A sensible fallback when exam.yaml has no explicit plan: one 20-question,
  /// 25-minute module per domain.
  factory TimedTestPlan.defaultFor(List<String> domains) => TimedTestPlan(
    modules: [
      for (final d in domains)
        TestModule(name: _titleCase(d), domain: d, count: 20, minutes: 25),
    ],
  );
}

/// Which scale an exam reports on.
enum ScoreScale {
  /// SAT: each section 200–800, total 400–1600 (sum of sections).
  sat1600,

  /// PSAT/NMSQT and PSAT 10: the SAT's scale shifted down 40 points, each
  /// section 160–760, total = sum of the sections (320–1520).
  psat1520,

  /// PSAT 8/9: the SAT's scale shifted down 80 points, each section 120–720,
  /// total = sum of the sections (240–1440).
  psat1440,

  /// ACT: each section 1–36, composite = rounded mean of the composite domains.
  act36,

  /// AP exams: one score from 1 to 5.
  ap5,

  /// Fallback: percent correct per section and overall.
  percent;

  static ScoreScale parse(String? value) {
    switch (value) {
      case 'sat_1600':
        return ScoreScale.sat1600;
      case 'psat_1520':
        return ScoreScale.psat1520;
      case 'psat_1440':
        return ScoreScale.psat1440;
      case 'act_36':
        return ScoreScale.act36;
      case 'ap_5':
        return ScoreScale.ap5;
      case 'percent':
        return ScoreScale.percent;
      default:
        return ScoreScale.percent;
    }
  }
}

/// How to report scores for an exam.
class ScoringSpec {
  const ScoringSpec({
    this.scale = ScoreScale.percent,
    this.compositeDomains = const [],
    this.compositeLabel = 'Overall',
  });

  final ScoreScale scale;

  /// Domains that count toward the composite/total. Empty = all domains.
  final List<String> compositeDomains;

  /// Label for the headline number ("Total score", "Composite score").
  final String compositeLabel;

  factory ScoringSpec.fromJson(Map<String, dynamic> json) => ScoringSpec(
    scale: ScoreScale.parse(json['type']?.toString()),
    compositeDomains: (json['composite_domains'] as List? ?? const [])
        .map((e) => e.toString())
        .toList(),
    compositeLabel:
        json['composite_label'] as String? ??
        switch (ScoreScale.parse(json['type']?.toString())) {
          ScoreScale.sat1600 ||
          ScoreScale.psat1520 ||
          ScoreScale.psat1440 => 'Estimated total score',
          ScoreScale.act36 => 'Estimated composite score',
          ScoreScale.ap5 => 'Estimated AP score',
          ScoreScale.percent => 'Overall accuracy',
        },
  );
}

String _titleCase(String id) => id
    .split('_')
    .where((w) => w.isNotEmpty)
    .map((w) => w[0].toUpperCase() + w.substring(1))
    .join(' ');
