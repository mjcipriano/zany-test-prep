import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/credits_providers.dart';
import 'package:zany_test_prep/data/repositories/credits_repository.dart';
import 'package:zany_test_prep/domain/models/exam.dart';
import 'package:zany_test_prep/features/settings/credits_screen.dart';

import '../helpers/a11y_harness.dart';

const _exams = [
  ExamInfo(id: 'sat', name: 'SAT', displayName: 'Digital SAT'),
  ExamInfo(id: 'apush', name: 'AP U.S. History', displayName: 'x'),
];

/// The app's credit files, with a ledger of two pictures in place of its own.
final _pictures = [
  {
    'id': 'apush-b',
    'title': 'The road',
    'creator': 'B. Maker',
    'date': '1880',
    'source_url': 'https://www.loc.gov/item/2/',
    'rights': 'No known restrictions on publication.',
    'rights_url': 'https://www.loc.gov/item/2/',
  },
  {
    'id': 'apush-a',
    'title': 'A bridge',
    'creator': 'A. Maker',
    'date': '1901',
    'source_url': 'https://www.loc.gov/item/1/',
    'rights': 'Public domain',
    'rights_url': 'https://www.loc.gov/rights/',
  },
];

final _credits = CreditsRepository(
  reader: (path) async => path == 'content/images/apush.json'
      ? jsonEncode(_pictures)
      : File(path).readAsStringSync(),
);

void main() {
  test('groups: the credit file, then the pictures of each exam', () async {
    final groups = await _credits.load(_exams);
    final titles = [for (final g in groups) g.title];
    expect(titles.first, 'Maps');
    expect(titles.last, 'Pictures: AP U.S. History');
    final pictures = groups.last.credits;
    expect([for (final c in pictures) c.name], ['A bridge', 'The road']);
    expect(pictures.first.by, 'A. Maker, 1901');
    expect(pictures.first.license, '“Public domain”');
    expect(pictures.first.licenseUrl, 'https://www.loc.gov/rights/');
    expect(pictures.last.licenseUrl, isEmpty, reason: 'the same page twice');
  });

  test('the borders are credited as their licence asks', () async {
    final groups = await _credits.load(_exams);
    final credit = groups
        .expand((g) => g.credits)
        .firstWhere((c) => c.name.contains('Cliopatria'));
    expect(credit.by, contains('Bennett'));
    expect(credit.license, contains('CC BY 4.0'));
    expect(credit.licenseUrl, 'https://creativecommons.org/licenses/by/4.0/');
    expect(credit.use, contains('changed'));
  });

  testWidgets('the screen lists every group and the packages', (tester) async {
    tester.view.physicalSize = const Size(360, 6000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final groups = await tester.runAsync(() => _credits.load(_exams));
    await tester.pumpWidget(
      ProviderScope(
        overrides: [creditsProvider.overrideWith((ref) async => groups!)],
        child: const MaterialApp(home: CreditsScreen()),
      ),
    );
    await tester.pumpAndSettle();
    for (final group in groups!) {
      expect(find.text(group.title.toUpperCase()), findsOneWidget);
      for (final credit in group.credits) {
        expect(find.text(credit.name), findsOneWidget);
      }
    }
    await tester.tap(find.text('Open-source packages'));
    await tester.pumpAndSettle();
    expect(find.byType(LicensePage), findsOneWidget);
  });

  testWidgets('About leads to it, with the files the app ships', (
    tester,
  ) async {
    await pumpPhone(tester);
    await openRoute(tester, '/about');
    await tester.scrollUntilVisible(find.text('Sources and credits'), 200);
    await tester.pumpAndSettle();
    await tester.tap(find.text('Sources and credits'));
    await tester.pumpAndSettle();
    expect(find.byType(CreditsScreen), findsOneWidget);
    expect(find.text('Natural Earth'), findsOneWidget);
  });
}
