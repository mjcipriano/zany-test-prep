import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../domain/models/content_bundle.dart';
import 'app_controller.dart';

/// An exam's content with its practice bank, by exam id. Home asks for the
/// exam it shows, so the bank loads in the background once Home is there, and
/// is usually in before a practice screen needs it. When nothing asks for an
/// exam any more (the student has switched to another one) its bank is
/// dropped: that of the SAT is some 50 MB in memory.
///
/// Screens that draw from all questions use the `AllQuestions` widget, which
/// shows the waiting and the failing too. To try again after a failure,
/// invalidate the provider.
final allQuestionsProvider = FutureProvider.autoDispose
    .family<ContentBundle, String>((ref, examId) async {
      final content = ref.watch(contentRepositoryProvider);
      // Let the frame that asked be drawn first.
      await Future<void>.delayed(Duration.zero);
      return content.loadAll(examId);
    });
