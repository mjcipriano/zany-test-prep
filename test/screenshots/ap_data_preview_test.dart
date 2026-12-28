@Tags(['screenshots'])
library;

import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/design/theme.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

import '../helpers/adaptive_fixtures.dart';
import '../helpers/fonts.dart';

// Phone previews (360 logical pixels wide, 3x) of the AP questions on data and
// the reasoning questions: one of each kind of graph, diagram, table and
// program. Each shot is the whole scrolling column. Written to build/previews/.
//
//   flutter test --tags screenshots test/screenshots/ap_data_preview_test.dart

final _outDir = Directory('build/previews');
final _boundaryKey = GlobalKey();

Future<void> _shoot(WidgetTester tester, String name) async {
  await tester.pumpAndSettle();
  await tester.runAsync(() async {
    final boundary =
        _boundaryKey.currentContext!.findRenderObject()
            as RenderRepaintBoundary;
    final image = await boundary.toImage(pixelRatio: 3.0);
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    _outDir.createSync(recursive: true);
    File(
      '${_outDir.path}/$name.png',
    ).writeAsBytesSync(bytes!.buffer.asUint8List());
    image.dispose();
  });
}

const _ids = {
  'apbio': {
    'cladograms': 'apbio-bio-bio-evolution-medium-d0001',
    'pedigrees': 'apbio-bio-bio-heredity-medium-d0006',
    'enzyme_curves': 'apbio-bio-bio-enzymes-medium-d0001',
    'signal_response': 'apbio-bio-bio-signaling-medium-d0001',
  },
  'apchem': {
    'reaction_heat': 'apchem-chem-enthalpy-medium-d0001',
    'particle_boxes': 'apchem-chem-stoichiometry-medium-d0001',
    'photoelectron': 'apchem-chem-atomic-structure-trends-medium-d0001',
    'titrations': 'apchem-chem-buffers-titrations-medium-d0001',
    'speed_curves': 'apchem-chem-gases-medium-d0006',
    'heating_curves': 'apchem-chem-calorimetry-medium-d0001',
  },
  'appsych': {
    'practice_schedules': 'appsych-psy-psy-memory-medium-d0004',
    'signal_detection': 'appsych-psy-psy-perception-medium-d0001',
    'hypnogram': 'appsych-psy-psy-brain-medium-d0001',
    'action_potential': 'appsych-psy-psy-neurons-medium-d0001',
    'normal_scores': 'appsych-psy-psy-intelligence-medium-d0001',
    'scatterplots': 'appsych-psy-psy-research-medium-d0014',
    'conditioning_curve': 'appsych-psy-psy-learning-medium-d0001',
  },
  'apgov': {
    'court_votes': 'apgov-gov-gov-judiciary-medium-d0001',
    'electoral_votes': 'apgov-gov-gov-elections-medium-d0001',
    'grants': 'apgov-gov-gov-federalism-medium-d0001',
    'turnout': 'apgov-gov-gov-participation-medium-d0001',
    'districts': 'apgov-gov-gov-congress-medium-d0007',
  },
  'aphug': {
    'diffusion_table': 'aphug-hug-hug-culture-medium-d0001',
    'scale_and_density': 'aphug-hug-hug-population-medium-d0001',
    'bid_rent': 'aphug-hug-hug-agriculture-medium-d0001',
    'age_structure': 'aphug-hug-hug-population-medium-d0011',
    'development_table': 'aphug-hug-hug-development-medium-d0001',
  },
  'apphysics1': {
    'scaling': 'apphysics1-phys-angular-momentum-orbits-hard-d0001',
    'symbols': 'apphysics1-phys-angular-momentum-orbits-hard-d0004',
    'claims': 'apphysics1-phys-angular-momentum-orbits-easy-d0004',
  },
  'apmicro': {
    'chains': 'apmicro-mic-mic-competition-hard-d0001',
    'demand_schedule': 'apmicro-mic-mic-imperfect-hard-d0005',
  },
  'apmacro': {
    'gdp_table': 'apmacro-mac-mac-gdp-hard-d0001',
    't_account': 'apmacro-mac-mac-money-hard-d0005',
    'price_basket': 'apmacro-mac-mac-indicators-hard-d0001',
  },
  'apcsp': {
    'missing_condition': 'apcsp-csp-csp-control-hard-d0001',
    'failing_test': 'apcsp-csp-csp-development-hard-d0001',
    'speedup': 'apcsp-csp-csp-algorithms-hard-d0001',
  },
};

void main() {
  setUpAll(() => loadRealFonts(emoji: true));

  for (final exam in _ids.entries) {
    testWidgets('${exam.key} data previews', skip: !kRealFontsAvailable, (
      tester,
    ) async {
      final bundle = realBundle(exam.key);
      addTearDown(tester.view.reset);
      tester.view.devicePixelRatio = 1.0;
      tester.view.physicalSize = const Size(360, 1100);
      for (final entry in exam.value.entries) {
        final question = bundle.questions.firstWhere(
          (q) => q.id == entry.value,
        );
        await tester.pumpWidget(
          RepaintBoundary(
            key: _boundaryKey,
            child: MaterialApp(
              debugShowCheckedModeBanner: false,
              theme: AppTheme.light(),
              home: Scaffold(
                body: SafeArea(
                  child: QuestionView(
                    question: question,
                    answered: false,
                    selectedChoiceId: null,
                    textController: TextEditingController(),
                    onSelectChoice: (_) {},
                  ),
                ),
              ),
            ),
          ),
        );
        await _shoot(tester, 'data_${exam.key}_${entry.key}');
        expect(tester.takeException(), isNull, reason: entry.key);
      }
    });
  }
}
