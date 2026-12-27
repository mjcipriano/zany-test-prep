import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/all_questions.dart';
import '../../app/app_controller.dart';
import '../../design/theme.dart';
import '../../domain/models/content_bundle.dart';

/// Shows [builder] with the active exam once all its questions are loaded.
/// They come in the background after the start (see [allQuestionsProvider]),
/// so most of the time that is at once; a student who is faster sees a page
/// that says so, and one that offers to try again if the load failed.
class AllQuestions extends ConsumerWidget {
  const AllQuestions({super.key, required this.title, required this.builder});

  /// The app bar's title while there is nothing else to show.
  final String title;
  final Widget Function(ContentBundle bundle) builder;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final examId = ref.watch(
      appControllerProvider.select((data) => data.valueOrNull?.bundle.exam.id),
    );
    if (examId == null) return _page(const [CircularProgressIndicator()]);
    final all = allQuestionsProvider(examId);
    return ref
        .watch(all)
        .when(
          skipLoadingOnRefresh: false,
          data: builder,
          loading: () => _page(const [
            CircularProgressIndicator(),
            Gap.m,
            Text('Getting the questions ready…', textAlign: TextAlign.center),
          ]),
          error: (_, _) => _page([
            const Text(
              'The practice questions could not be loaded. Your lessons '
              'still work.',
              textAlign: TextAlign.center,
            ),
            Gap.m,
            FilledButton(
              onPressed: () => ref.invalidate(all),
              child: const Text('Try again'),
            ),
          ]),
        );
  }

  Widget _page(List<Widget> children) => Scaffold(
    appBar: AppBar(title: Text(title)),
    body: Center(
      child: SingleChildScrollView(
        padding: kPagePadding,
        child: Column(mainAxisSize: MainAxisSize.min, children: children),
      ),
    ),
  );
}
