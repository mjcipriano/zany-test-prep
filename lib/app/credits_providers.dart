import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/repositories/credits_repository.dart';
import '../domain/models/credit.dart';
import 'app_controller.dart';

/// Reads the credit files (overridable in tests).
final creditsRepositoryProvider = Provider<CreditsRepository>(
  (ref) => CreditsRepository(),
);

/// Everything the credits screen lists.
final creditsProvider = FutureProvider<List<CreditGroup>>((ref) async {
  final exams = await ref.read(contentRepositoryProvider).enabledExams();
  return ref.read(creditsRepositoryProvider).load(exams);
});
