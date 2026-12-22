import 'dart:async';

import 'package:flutter/foundation.dart';

/// Counts the time spent on a task. It only measures: it can be started,
/// paused, or ignored, and it runs on past the suggested time.
class PracticeClock extends ChangeNotifier {
  PracticeClock({required DateTime Function() now, int seconds = 0})
    : _now = now,
      _banked = Duration(seconds: seconds);

  final DateTime Function() _now;

  /// Time from earlier stretches; the current one is counted from
  /// [_startedAt].
  Duration _banked;
  DateTime? _startedAt;
  Timer? _ticker;

  bool get running => _startedAt != null;

  int get seconds => _elapsed.inSeconds;

  Duration get _elapsed {
    final started = _startedAt;
    if (started == null) return _banked;
    final stretch = _now().difference(started);
    // The phone's clock can be set back while the task is open.
    return stretch.isNegative ? _banked : _banked + stretch;
  }

  void start() {
    if (running) return;
    _startedAt = _now();
    _ticker = Timer.periodic(
      const Duration(seconds: 1),
      (_) => notifyListeners(),
    );
    notifyListeners();
  }

  void pause() {
    if (!running) return;
    _banked = _elapsed;
    _stop();
    notifyListeners();
  }

  /// Back to zero, not running.
  void reset() {
    _banked = Duration.zero;
    _stop();
    notifyListeners();
  }

  void _stop() {
    _startedAt = null;
    _ticker?.cancel();
    _ticker = null;
  }

  @override
  void dispose() {
    _ticker?.cancel();
    super.dispose();
  }
}

/// "5:07", "62:10": minutes and seconds.
String clockText(int seconds) =>
    '${seconds ~/ 60}:${(seconds % 60).toString().padLeft(2, '0')}';
