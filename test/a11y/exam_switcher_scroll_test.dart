import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../helpers/a11y_harness.dart';

/// On a 360x780 phone the exam list is taller than the space under the
/// title, so it must scroll: the last exam has to be reachable and pickable
/// however long the list grows.
void main() {
  testWidgets('the exam list scrolls to its last exam on a phone', (
    tester,
  ) async {
    await pumpPhone(tester);
    await tester.tap(find.byTooltip('Switch exam'));
    await tester.pumpAndSettle();

    final first = find.byKey(const Key('exam-option-sat'));
    final last = find.byKey(const Key('exam-option-aphug'));
    final position = Scrollable.of(tester.element(last)).position;
    final screen = tester.view.physicalSize / tester.view.devicePixelRatio;

    // Opens at the top, with more below than fits.
    expect(position.pixels, 0);
    expect(position.maxScrollExtent, greaterThan(40));
    expect(tester.getRect(last).top, greaterThan(screen.height - 60));
    // The menu hangs under the title instead of covering it.
    expect(tester.getRect(first).top, greaterThan(kToolbarHeight));

    // A finger drag moves the list.
    await tester.drag(
      find.byKey(const Key('exam-option-apchem')),
      const Offset(0, -300),
    );
    await tester.pumpAndSettle();
    expect(position.pixels, greaterThan(40));

    // The last exam can be brought into view and picked.
    await tester.ensureVisible(last);
    await tester.pumpAndSettle();
    expect(tester.getRect(last).bottom, lessThan(screen.height));
    await tester.tap(last);
    await tester.pumpAndSettle();
    expect(find.text('Switched to the AP Human Geo exam.'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
