import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../core/sound_service.dart';
import 'app_controller.dart';

/// Sound effects and haptics, honouring the Sound and Haptics switches in
/// Settings. Screens go through this rather than the [SoundService] so no
/// call site can forget to check the profile.
class FeedbackEffects {
  FeedbackEffects(this._ref);

  final Ref _ref;

  bool get _soundOn =>
      _ref.read(appControllerProvider).valueOrNull?.profile?.soundOn ?? true;

  bool get _hapticsOn =>
      _ref.read(appControllerProvider).valueOrNull?.profile?.hapticsOn ?? true;

  /// Plays [sfx] if sound is on.
  void play(Sfx sfx) {
    if (_soundOn) _ref.read(soundServiceProvider).play(sfx);
  }

  /// Choosing one of several options (an answer, an exam, a goal): the
  /// lightest tick and a soft click.
  void select() {
    if (_hapticsOn) HapticFeedback.selectionClick();
    play(Sfx.select);
  }

  /// The verdict on an answer: a light tap and chime when [correct], a heavy
  /// tap and buzz when not.
  void answer({required bool correct}) {
    if (_hapticsOn) {
      correct ? HapticFeedback.lightImpact() : HapticFeedback.heavyImpact();
    }
    play(correct ? Sfx.correct : Sfx.incorrect);
  }

  /// The end of a lesson or review; [levelUp] swaps in the level-up fanfare.
  void lessonComplete({required bool levelUp}) {
    if (_hapticsOn) HapticFeedback.mediumImpact();
    play(levelUp ? Sfx.levelUp : Sfx.lessonComplete);
  }
}

final feedbackProvider = Provider<FeedbackEffects>(FeedbackEffects.new);
