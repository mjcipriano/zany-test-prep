import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/features/home/skill_icons.dart';
import 'package:zany_test_prep/features/home/skill_path.dart';

import '../helpers/adaptive_fixtures.dart';

void main() {
  test('subjects get their own icons', () {
    expect(skillIcon('psy_memory', 'psychology'), Icons.psychology_rounded);
    expect(skillIcon('gov_congress', 'us_government'), Icons.gavel_rounded);
    expect(skillIcon('hug_urban', 'human_geography'), Icons.public_rounded);
    expect(skillIcon('bio_cells', 'biology'), Icons.biotech_rounded);
    expect(
      skillIcon('wh_exchange', 'world_history'),
      Icons.history_edu_rounded,
    );
    expect(
      skillIcon('apush_p3_republic', 'us_history'),
      Icons.history_edu_rounded,
    );
    expect(skillIcon('stat_normal', 'statistics_ap'), Icons.bar_chart_rounded);
    expect(skillIcon('chain_rule', 'calculus_ab'), Icons.functions_rounded);
    expect(skillIcon('rate_laws', 'chemistry'), Icons.science_rounded);
    expect(skillIcon('collisions', 'physics_1'), Icons.bolt_rounded);
    expect(skillIcon('punctuation', 'english'), Icons.edit_rounded);
    expect(
      skillIcon('lang_fallacies', 'english_language'),
      Icons.record_voice_over_rounded,
    );
    expect(
      skillIcon('lang_claims', 'english_language'),
      Icons.menu_book_rounded,
    );
    expect(skillIcon('lang_revision', 'english_language'), Icons.edit_rounded);
  });

  test('an unknown skill falls back to its domain, then to the study icon', () {
    expect(skillIcon('something_new', 'math'), Icons.calculate_rounded);
    expect(skillIcon('something_new', 'elsewhere'), Icons.school_rounded);
  });

  test('every skill of every exam resolves to a subject or domain icon', () {
    for (final id in [
      'sat',
      'psat',
      'psat89',
      'act',
      'apes',
      'apcsp',
      'apeuro',
      'apmacro',
      'apmicro',
      'aplit',
      'apprecalc',
      'apcalcab',
      'apcalcbc',
      'apstats',
      'apphysics1',
      'apchem',
      'apbio',
      'apush',
      'apworld',
      'apgov',
      'appsych',
      'aphug',
      'aplang',
    ]) {
      final bundle = realBundle(id);
      for (final domain in bundle.domainIds) {
        for (final unit in groupIntoUnits(bundle.lessonsForDomain(domain))) {
          expect(
            skillIcon(unit.skillId, domain),
            isNot(Icons.school_rounded),
            reason: '$id: ${unit.skillId} in $domain has only the default',
          );
        }
      }
    }
  });

  test('exams are grouped into runs that share a heading', () {
    const exams = [
      ExamInfo(id: 'a', name: 'A', displayName: 'A', group: 'One'),
      ExamInfo(id: 'b', name: 'B', displayName: 'B', group: 'One'),
      ExamInfo(id: 'c', name: 'C', displayName: 'C', group: 'Two'),
    ];
    final groups = ExamInfo.grouped(exams);
    expect([for (final g in groups) g.$1], ['One', 'Two']);
    expect([for (final g in groups) g.$2.length], [2, 1]);
    // No groups at all: one run with an empty heading, which prints nothing.
    final plain = ExamInfo.grouped(const [
      ExamInfo(id: 'a', name: 'A', displayName: 'A'),
      ExamInfo(id: 'b', name: 'B', displayName: 'B'),
    ]);
    expect(plain.single.$1, '');
  });
}
