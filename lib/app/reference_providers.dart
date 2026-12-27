import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/repositories/reference_repository.dart';
import '../domain/models/reference_sheet.dart';
import 'app_controller.dart';

/// Provides the reference-sheet files (overridable in tests).
final referenceRepositoryProvider = Provider<ReferenceRepository>(
  (ref) => ReferenceRepository(),
);

/// What the active exam gives students on test day; null until it is loaded
/// and for an exam the index does not know.
final examReferenceProvider = FutureProvider<ReferenceEntry?>((ref) async {
  final examId = ref.watch(
    appControllerProvider.select((d) => d.valueOrNull?.bundle.exam.id),
  );
  if (examId == null) return null;
  return (await ref.read(referenceRepositoryProvider).index())[examId];
});

/// The active exam's sheet, or null when it has none.
final examSheetProvider = FutureProvider<ReferenceSheet?>((ref) async {
  final id = (await ref.watch(examReferenceProvider.future))?.sheetId;
  if (id == null) return null;
  return ref.read(referenceRepositoryProvider).sheet(id);
});

/// The section last looked at on each sheet (by sheet id), so that opening
/// the sheet again shows the same table. Kept until the app closes.
final referenceSectionProvider = StateProvider.family<String?, String>(
  (ref, sheetId) => null,
);
