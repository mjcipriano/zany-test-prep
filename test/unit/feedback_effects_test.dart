import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/app/app_controller.dart';
import 'package:zany_test_prep/app/feedback_effects.dart';
import 'package:zany_test_prep/core/sound_service.dart';
import 'package:zany_test_prep/data/local/key_value_store.dart';
import 'package:zany_test_prep/data/repositories/progress_repository.dart';
import 'package:zany_test_prep/domain/models/profile.dart';

import '../helpers/pump_app.dart';

class _RecordingSound implements SoundService {
  final played = <Sfx>[];

  @override
  Future<void> play(Sfx sfx) async => played.add(sfx);

  @override
  void dispose() {}
}

/// A container for an onboarded user whose Sound switch is [soundOn].
Future<(ProviderContainer, _RecordingSound)> _container({
  required bool soundOn,
}) async {
  final store = MemoryStore();
  final repo = ProgressRepository(store);
  await repo.saveProfile(
    UserProfile.initial('sat', 10).copyWith(soundOn: soundOn, hapticsOn: false),
  );
  await repo.setOnboarded(true);
  final sound = _RecordingSound();
  final container = ProviderContainer(
    overrides: [
      ...testOverrides(store),
      soundServiceProvider.overrideWithValue(sound),
    ],
  );
  addTearDown(container.dispose);
  await container.read(appControllerProvider.future);
  return (container, sound);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('plays effects while sound is on', () async {
    final (container, sound) = await _container(soundOn: true);
    final fx = container.read(feedbackProvider);
    fx.play(Sfx.select);
    fx.select();
    fx.answer(correct: true);
    fx.answer(correct: false);
    fx.lessonComplete(levelUp: false);
    fx.lessonComplete(levelUp: true);
    expect(sound.played, [
      Sfx.select,
      Sfx.select,
      Sfx.correct,
      Sfx.incorrect,
      Sfx.lessonComplete,
      Sfx.levelUp,
    ]);
  });

  test('stays silent once sound is switched off', () async {
    final (container, sound) = await _container(soundOn: false);
    final fx = container.read(feedbackProvider);
    // Every route to a sound: UI taps, answers, lesson ends, and the store,
    // chest and avatar screens' fanfares (which all go through play).
    fx.play(Sfx.levelUp);
    fx.select();
    fx.answer(correct: true);
    fx.lessonComplete(levelUp: true);
    expect(sound.played, isEmpty);
  });
}
