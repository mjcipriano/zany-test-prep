import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/app_controller.dart';
import '../../domain/models/content_bundle.dart';
import '../../domain/models/question.dart';
import '../../domain/services/review_engine.dart';
import '../lessons/lesson_player.dart';
import '../practice/all_questions.dart';

/// Plays the spaced-review queue: the most-needed missed questions first.
///
/// The session's question list is computed once when the screen opens. It
/// must not be recomputed on rebuild: completing the session updates the
/// review queue (answered items are rescheduled), and a rebuild that swapped
/// the player for the "nothing to review" state would unmount the player
/// before its summary could show.
///
/// The practice bank is waited for only when one of the questions is in it.
class ReviewScreen extends ConsumerStatefulWidget {
  const ReviewScreen({super.key});

  @override
  ConsumerState<ReviewScreen> createState() => _ReviewScreenState();
}

class _ReviewScreenState extends ConsumerState<ReviewScreen> {
  late final bool _waits;
  List<Question>? _questions;

  @override
  void initState() {
    super.initState();
    final data = ref.read(appControllerProvider).requireValue;
    final due = _dueIn(data.bundle);
    _waits = due.any(data.bundle.isInBank);
    if (!_waits) _questions = _pick(data.bundle, due);
  }

  List<String> _dueIn(ContentBundle bundle) =>
      const ReviewEngine().dueQuestionIds(
        ref.read(appControllerProvider).requireValue.progress,
        limit: 12,
        bundle: bundle,
      );

  static List<Question> _pick(ContentBundle bundle, List<String> ids) => [
    for (final id in ids)
      if (bundle.question(id) != null) bundle.question(id)!,
  ];

  @override
  Widget build(BuildContext context) => _waits
      ? AllQuestions(
          title: 'Review',
          builder: (bundle) =>
              _session(_questions ??= _pick(bundle, _dueIn(bundle))),
        )
      : _session(_questions!);

  Widget _session(List<Question> questions) {
    if (questions.isEmpty) {
      return Scaffold(
        appBar: AppBar(title: const Text('Review')),
        body: const Center(
          child: Padding(
            padding: EdgeInsets.all(24),
            child: Text(
              'Nothing to review right now.\nMiss a question in a lesson and it '
              'will show up here for practice.',
              textAlign: TextAlign.center,
            ),
          ),
        ),
      );
    }

    return LessonPlayer(
      title: 'Review',
      questions: questions,
      isReview: true,
      onComplete: (results) => ref
          .read(appControllerProvider.notifier)
          .completeReview(results: results),
    );
  }
}
