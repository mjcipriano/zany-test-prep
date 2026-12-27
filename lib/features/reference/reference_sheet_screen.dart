import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/reference_providers.dart';
import '../../domain/models/reference_sheet.dart';
import 'reference_sheet_view.dart';

/// The active exam's reference sheet on a page of its own, opened from Home.
class ReferenceSheetScreen extends ConsumerWidget {
  const ReferenceSheetScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final sheet = ref.watch(examSheetProvider);
    final entry = ref.watch(examReferenceProvider).valueOrNull;
    return Scaffold(
      appBar: AppBar(title: const Text('Reference sheet')),
      body: SafeArea(
        child: sheet.when(
          data: (sheet) => sheet == null
              ? _Message(
                  entry == null || entry.note.isEmpty
                      ? 'There is no reference sheet for this exam.'
                      : entry.note,
                )
              : ReferenceSheetView(sheet: sheet),
          loading: () => const Center(child: CircularProgressIndicator()),
          error: (_, _) => const _Message(_failed),
        ),
      ),
    );
  }
}

const _failed = 'The reference sheet could not be opened.';

class _Message extends StatelessWidget {
  const _Message(this.text);
  final String text;

  @override
  Widget build(BuildContext context) => Center(
    child: Padding(
      padding: const EdgeInsets.all(24),
      child: Text(text, textAlign: TextAlign.center),
    ),
  );
}

/// Opens the active exam's reference sheet over the question. Nothing is
/// shown when the exam gives none, or not in this part of it.
class ReferenceButton extends ConsumerWidget {
  const ReferenceButton({super.key, this.domain});

  /// The domain of the question on screen.
  final String? domain;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final entry = ref.watch(examReferenceProvider).valueOrNull;
    if (entry == null || !entry.covers(domain)) return const SizedBox.shrink();
    return IconButton(
      key: const Key('open-reference'),
      tooltip: 'Reference sheet',
      icon: const Icon(Icons.functions_rounded),
      onPressed: () async {
        final messenger = ScaffoldMessenger.of(context);
        final ReferenceSheet? sheet;
        try {
          sheet = await ref.read(examSheetProvider.future);
        } on Object {
          messenger.showSnackBar(const SnackBar(content: Text(_failed)));
          return;
        }
        if (sheet == null || !context.mounted) return;
        await showReferenceSheet(context, sheet);
      },
    );
  }
}

const _routeName = 'reference-sheet';

/// Shows [sheet] over the page, which stays as it is underneath: a running
/// clock goes on, and the answer and the scroll position are kept.
Future<void> showReferenceSheet(BuildContext context, ReferenceSheet sheet) =>
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      showDragHandle: true,
      // Light enough to read the clock through.
      barrierColor: Colors.black38,
      routeSettings: const RouteSettings(name: _routeName),
      builder: (context) => DraggableScrollableSheet(
        expand: false,
        // Never the whole screen: the app bar stays in view, with the time
        // left in a practice test.
        initialChildSize: 0.9,
        minChildSize: 0.5,
        maxChildSize: 0.9,
        builder: (context, controller) => Column(
          key: const Key('reference-sheet'),
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 8, 4),
              child: Row(
                children: [
                  Expanded(
                    child: Semantics(
                      header: true,
                      child: Text(
                        sheet.title,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                    ),
                  ),
                  IconButton(
                    tooltip: 'Close reference sheet',
                    icon: const Icon(Icons.close_rounded),
                    onPressed: () => Navigator.of(context).pop(),
                  ),
                ],
              ),
            ),
            Expanded(
              child: ReferenceSheetView(sheet: sheet, controller: controller),
            ),
          ],
        ),
      ),
    );

/// Closes the sheet if it is open, for a page whose time has run out.
void closeReferenceSheet(BuildContext context) =>
    Navigator.of(context).popUntil((r) => r.settings.name != _routeName);

/// A line for the start of a practice test: whether the real exam gives a
/// sheet, for the exams where a student would wonder.
class ReferenceNote extends ConsumerWidget {
  const ReferenceNote({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final entry = ref.watch(examReferenceProvider).valueOrNull;
    if (entry == null) return const SizedBox.shrink();
    final text = entry.sheetId == null
        ? entry.note
        : 'As on the real exam, you can open a reference sheet'
              '${entry.domains.isEmpty ? '' : ' in Math'}. The clock keeps '
              'running.';
    if (text.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(top: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(
            Icons.functions_rounded,
            size: 20,
            color: Theme.of(context).colorScheme.primary,
          ),
          const SizedBox(width: 8),
          Expanded(child: Text(text)),
        ],
      ),
    );
  }
}
