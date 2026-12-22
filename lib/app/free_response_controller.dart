import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/repositories/progress_repository.dart';
import '../domain/models/free_response_draft.dart';
import 'app_controller.dart';

/// The time of day, for the free-response clock. It reads the wall clock
/// rather than counting ticks, because a student writing on paper lets the
/// phone sleep. Overridable in tests.
final wallClockProvider = Provider<DateTime Function()>((ref) => DateTime.now);

/// Holds the free-response drafts (`freeResponseDrafts.v1`) and writes them
/// through on every change, so writing survives leaving the screen, an app
/// kill, or a restart. Separate from [AppController] so saving while the
/// student types does not rebuild every screen that watches the app state.
class FreeResponseDraftsController extends AsyncNotifier<FreeResponseDrafts> {
  late ProgressRepository _repo;

  @override
  Future<FreeResponseDrafts> build() async {
    final store = await ref.watch(keyValueStoreProvider.future);
    _repo = ProgressRepository(store);
    return _repo.loadDrafts();
  }

  /// Saves (or replaces) the draft of one task.
  Future<void> save(FreeResponseDraft draft) =>
      _update((drafts) => drafts.put(draft));

  /// Forgets the draft of one task (the student starts over).
  Future<void> clear(String examId, String taskId) =>
      _update((drafts) => drafts.remove(examId, taskId));

  Future<void> _update(
    FreeResponseDrafts Function(FreeResponseDrafts) change,
  ) async {
    final loaded = await future;
    // Re-read: an earlier queued call may have changed the drafts meanwhile.
    final drafts = state.valueOrNull ?? loaded;
    final next = change(drafts);
    if (identical(next, drafts)) return;
    state = AsyncData(next);
    try {
      await _repo.saveDrafts(next);
    } catch (_) {
      // The draft is still in memory; the next save tries again.
    }
  }
}

final freeResponseDraftsProvider =
    AsyncNotifierProvider<FreeResponseDraftsController, FreeResponseDrafts>(
      FreeResponseDraftsController.new,
    );
