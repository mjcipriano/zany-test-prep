import 'package:flutter/widgets.dart';

extension MotionContext on BuildContext {
  /// Whether the system asks apps to avoid animations (Android's "Remove
  /// animations"). Animated widgets jump straight to their end state.
  bool get reduceMotion => MediaQuery.maybeDisableAnimationsOf(this) ?? false;
}
