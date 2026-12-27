import 'package:flutter/material.dart';

/// The icon shown on a skill's card on the home path, chosen from the skill
/// and domain ids so each subject area looks different at a glance.
///
/// A course that is one subject throughout (calculus, physics, chemistry) uses
/// that subject's icon. Otherwise rules are checked in order: the first whose
/// keyword appears in the skill id wins, then the domain id decides, then the
/// general study icon.
IconData skillIcon(String skillId, String domainId) {
  final skill = skillId.toLowerCase();
  final course = domainId.toLowerCase();
  if (course.startsWith('calculus')) return Icons.functions_rounded;
  if (course.contains('physics')) return Icons.bolt_rounded;
  if (course.contains('chem')) return Icons.science_rounded;
  for (final (keys, icon) in _bySkill) {
    for (final key in keys) {
      if (skill.contains(key)) return icon;
    }
  }
  for (final (keys, icon) in _byDomain) {
    for (final key in keys) {
      if (course.contains(key)) return icon;
    }
  }
  return Icons.school_rounded;
}

const List<(List<String>, IconData)> _bySkill = [
  // course prefixes
  (['psy_'], Icons.psychology_rounded),
  (['hug_'], Icons.public_rounded),
  (['gov_'], Icons.gavel_rounded),
  (['bio_'], Icons.biotech_rounded),
  (['wh_', 'apush'], Icons.history_edu_rounded),
  (['eu_'], Icons.castle_rounded),
  (['env_'], Icons.eco_rounded),
  (['mac_'], Icons.account_balance_rounded),
  (['mic_'], Icons.storefront_rounded),
  (['csp_'], Icons.code_rounded),
  // AP English Literature: poems, prose and plays, then the terms
  (['lit_poem_', 'lit_poetics'], Icons.auto_stories_rounded),
  (['lit_prose_', 'lit_narrative'], Icons.menu_book_rounded),
  (['lit_drama'], Icons.theater_comedy_rounded),
  (['lit_'], Icons.format_quote_rounded),
  // AP English Language: reading, revising, then the terms of rhetoric
  (
    ['lang_situation', 'lang_claims', 'lang_reasoning', 'lang_style'],
    Icons.menu_book_rounded,
  ),
  (
    ['lang_audience', 'lang_evidence', 'lang_organization', 'lang_revision'],
    Icons.edit_rounded,
  ),
  (['lang_'], Icons.record_voice_over_rounded),
  // statistics and data
  (
    [
      'stat_',
      'statistic',
      'probab',
      'scatter',
      'data_',
      'two_way',
      'regression',
    ],
    Icons.bar_chart_rounded,
  ),
  // calculus
  (
    [
      'limit',
      'continuity',
      'deriv',
      'chain_rule',
      'implicit',
      'integra',
      'riemann',
      'fundamental_theorem',
      'substitution',
      'series',
      'slope_field',
      'separable',
      'related_rates',
      'mvt',
      'curve_analysis',
      'lhopital',
      'euler',
    ],
    Icons.functions_rounded,
  ),
  // trigonometry and waves
  (
    ['trig', 'sinus', 'unit_circle', 'polar', 'parametric', 'shm_'],
    Icons.show_chart_rounded,
  ),
  // geometry
  (
    ['triangle', 'circle', 'area_volume', 'geometry', 'angle', 'coordinate'],
    Icons.change_history_rounded,
  ),
  // chemistry
  (
    [
      'mole',
      'atomic',
      'bonding',
      'lewis',
      'intermolecular',
      'gases',
      'solution',
      'stoich',
      'reaction',
      'rate_law',
      'mechanism',
      'calorimetry',
      'enthalpy',
      'equilibrium',
      'acid',
      'buffer',
      'entropy',
      'electrochem',
    ],
    Icons.science_rounded,
  ),
  // physics
  (
    [
      'motion',
      'newton',
      'friction',
      'circular',
      'work_power',
      'energy',
      'momentum',
      'collision',
      'torque',
      'rotation',
      'angular',
      'pressure',
      'fluid',
    ],
    Icons.bolt_rounded,
  ),
  // writing conventions
  (
    [
      'punctuation',
      'sentence',
      'verb',
      'pronoun',
      'modifier',
      'parallel',
      'transition',
      'grammar',
      'conventions',
      'rhetorical',
      'wordiness',
      'organization',
    ],
    Icons.edit_rounded,
  ),
  // reading
  (
    [
      'reading',
      'evidence',
      'inference',
      'central_idea',
      'main_idea',
      'vocab',
      'words_in_context',
      'passage',
      'purpose',
      'cross_text',
    ],
    Icons.menu_book_rounded,
  ),
];

const List<(List<String>, IconData)> _byDomain = [
  (['math', 'calculus', 'precalc'], Icons.calculate_rounded),
  (['reading', 'english', 'writing'], Icons.menu_book_rounded),
  (['science', 'chem', 'physics'], Icons.science_rounded),
  (['history', 'government'], Icons.history_edu_rounded),
];
