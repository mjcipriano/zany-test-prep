import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/app_controller.dart';
import '../../core/sound_service.dart';
import '../../design/widgets.dart';
import '../../domain/models/lesson.dart';
import '../../domain/models/lesson_resume.dart';
import '../../domain/models/question.dart';
import '../../domain/services/answer_checker.dart';
import '../../domain/services/game_service.dart';
import 'lesson_bottom_bar.dart';
import 'lesson_summary.dart';
import 'question_view.dart';
import 'teaching_view.dart';

enum _Phase { teaching, quiz, summary }

/// Plays through a teaching card + questions with immediate feedback, then a
/// summary. Used for both lessons and the review queue.
///
/// Lessons pass [onProgress] to have the attempt saved after every step, and
/// [resumeFrom] to continue a saved attempt at the same question (with the
/// same answers and feedback) instead of starting over.
class LessonPlayer extends ConsumerStatefulWidget {
  const LessonPlayer({
    super.key,
    required this.title,
    required this.questions,
    required this.onComplete,
    this.teachingCard,
    this.isReview = false,
    this.resumeFrom,
    this.onProgress,
    this.onAnswered,
  });

  final String title;
  final List<Question> questions;
  final TeachingCard? teachingCard;
  final bool isReview;
  final Future<LessonOutcome> Function(List<AnswerResult>) onComplete;

  /// A saved attempt to continue. Must already be validated against
  /// [questions] (see [LessonResume.isValidFor]).
  final LessonAttempt? resumeFrom;

  /// Called with the attempt so far whenever it changes (quiz started, answer
  /// checked, moved on). Null means progress is not saved (reviews).
  final ValueChanged<LessonAttempt>? onProgress;

  /// Called after each answer is checked, with its index. Adaptive sessions
  /// (Smart practice) use it to re-pick later entries of [questions] in place;
  /// the player reads the list fresh for every question.
  final void Function(int index, AnswerResult result)? onAnswered;

  @override
  ConsumerState<LessonPlayer> createState() => _LessonPlayerState();
}

class _LessonPlayerState extends ConsumerState<LessonPlayer> {
  static const _checker = AnswerChecker();

  late _Phase _phase = widget.teachingCard == null
      ? _Phase.quiz
      : _Phase.teaching;
  int _index = 0;
  bool _answered = false;
  bool _lastCorrect = false;
  String? _selectedChoiceId;
  final _textController = TextEditingController();
  final List<AnswerResult> _results = [];
  // Parallel to [_results]: what was picked/typed, for saving the attempt.
  final List<SavedAnswer> _saved = [];
  DateTime _questionStart = DateTime.now();
  DateTime _startedAt = DateTime.now();
  LessonOutcome? _outcome;
  bool _submitting = false;

  Question get _q => widget.questions[_index];

  bool get _canCheck {
    if (_q.type.isStudentProduced) {
      return _textController.text.trim().isNotEmpty;
    }
    return _selectedChoiceId != null;
  }

  @override
  void initState() {
    super.initState();
    final resume = widget.resumeFrom;
    if (resume != null) _restore(resume);
    // Re-evaluate the Check button as the user types a grid-in answer.
    _textController.addListener(_onTextChanged);
  }

  /// Rebuilds the in-memory attempt from a saved one. The results restored
  /// here are only handed to [LessonPlayer.onComplete] at the end, so no XP
  /// is granted for them twice.
  void _restore(LessonAttempt attempt) {
    _startedAt = attempt.startedAt;
    _index = attempt.index;
    for (var i = 0; i < attempt.answers.length; i++) {
      final a = attempt.answers[i];
      _saved.add(a);
      _results.add(
        AnswerResult(
          question: widget.questions[i],
          correct: a.correct,
          isReview: widget.isReview,
          responseMs: a.responseMs,
        ),
      );
    }
    if (attempt.teachingDone || widget.teachingCard == null) {
      _phase = _Phase.quiz;
    }
    if (attempt.showingFeedback) {
      final last = attempt.answers.last;
      _answered = true;
      _lastCorrect = last.correct;
      _selectedChoiceId = last.choiceId;
      _textController.text = last.produced ?? '';
    }
  }

  /// Reports the attempt so far to [LessonPlayer.onProgress] (saves it).
  void _emitProgress() {
    widget.onProgress?.call(
      LessonAttempt(
        teachingDone: true,
        index: _index,
        answers: List.unmodifiable(_saved),
        startedAt: _startedAt,
      ),
    );
  }

  void _onTextChanged() {
    if (!_answered && _q.type.isStudentProduced) setState(() {});
  }

  @override
  void dispose() {
    _textController.removeListener(_onTextChanged);
    _textController.dispose();
    super.dispose();
  }

  void _feedbackEffects(bool correct) {
    final profile = ref.read(appControllerProvider).valueOrNull?.profile;
    if (profile?.hapticsOn ?? true) {
      correct ? HapticFeedback.lightImpact() : HapticFeedback.heavyImpact();
    }
    if (profile?.soundOn ?? true) {
      ref
          .read(soundServiceProvider)
          .play(correct ? Sfx.correct : Sfx.incorrect);
    }
  }

  void _uiSound(Sfx sfx) {
    final profile = ref.read(appControllerProvider).valueOrNull?.profile;
    if (profile?.soundOn ?? true) ref.read(soundServiceProvider).play(sfx);
  }

  void _summaryEffects(LessonOutcome outcome) {
    final profile = ref.read(appControllerProvider).valueOrNull?.profile;
    if (profile?.hapticsOn ?? true) HapticFeedback.mediumImpact();
    if (profile?.soundOn ?? true) {
      final sound = ref.read(soundServiceProvider);
      sound.play(outcome.leveledUp ? Sfx.levelUp : Sfx.lessonComplete);
    }
  }

  void _check() {
    final correct = _checker.isCorrect(
      _q,
      choiceId: _selectedChoiceId,
      produced: _textController.text,
    );
    final responseMs = DateTime.now().difference(_questionStart).inMilliseconds;
    _results.add(
      AnswerResult(
        question: _q,
        correct: correct,
        isReview: widget.isReview,
        responseMs: responseMs,
      ),
    );
    final produced = _q.type.isStudentProduced;
    _saved.add(
      SavedAnswer(
        questionId: _q.id,
        correct: correct,
        responseMs: responseMs,
        choiceId: produced ? null : _selectedChoiceId,
        produced: produced ? _textController.text : null,
      ),
    );
    widget.onAnswered?.call(_index, _results.last);
    _feedbackEffects(correct);
    _announceFeedback(correct);
    setState(() {
      _answered = true;
      _lastCorrect = correct;
    });
    _emitProgress();
  }

  /// Tells screen-reader users how they did without moving their focus:
  /// "Correct!" or "Not quite. The answer is B: 42."
  void _announceFeedback(bool correct) {
    final q = _q;
    String? answer;
    if (!correct) {
      if (q.type.isStudentProduced) {
        answer = q.answer?.accepted.firstOrNull;
      } else {
        final c = q.correct;
        if (c != null) answer = '${c.id}: ${c.text}';
      }
    }
    SemanticsService.announce(
      correct
          ? 'Correct!'
          : 'Not quite.${answer == null ? '' : ' The answer is $answer.'}',
      Directionality.of(context),
    );
  }

  Future<void> _next() async {
    if (_submitting) return; // ignore a second tap while the result is saving
    if (_index < widget.questions.length - 1) {
      _uiSound(Sfx.advance);
      setState(() {
        _index++;
        _answered = false;
        _selectedChoiceId = null;
        _textController.clear();
        _questionStart = DateTime.now();
      });
      _emitProgress();
    } else {
      setState(() => _submitting = true);
      final outcome = await widget.onComplete(_results);
      if (!mounted) return;
      _summaryEffects(outcome);
      setState(() {
        _outcome = outcome;
        _phase = _Phase.summary;
        _submitting = false;
      });
    }
  }

  Future<bool> _confirmExit() async {
    if (_phase != _Phase.quiz) return true;
    final saved = widget.onProgress != null;
    final leave = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Leave lesson?'),
        content: Text(
          saved
              ? 'Your progress is saved. Come back anytime to pick up at '
                    'question ${_index + 1} of ${widget.questions.length}.'
              : 'Your progress in this lesson will not be saved. You can '
                    'start it again anytime.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Keep going'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Leave'),
          ),
        ],
      ),
    );
    return leave ?? false;
  }

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: _phase != _Phase.quiz,
      onPopInvokedWithResult: (didPop, _) async {
        if (didPop) return;
        if (await _confirmExit() && context.mounted) context.pop();
      },
      child: Scaffold(body: SafeArea(child: _buildPhase())),
    );
  }

  Widget _buildPhase() {
    switch (_phase) {
      case _Phase.teaching:
        return TeachingView(
          title: widget.title,
          card: widget.teachingCard!,
          onStart: () {
            setState(() {
              _phase = _Phase.quiz;
              _questionStart = DateTime.now();
              if (_results.isEmpty) _startedAt = DateTime.now();
            });
            _emitProgress();
          },
          onClose: () => context.pop(),
        );
      case _Phase.summary:
        return LessonSummary(
          outcome: _outcome!,
          questions: widget.questions,
          results: _results,
          isReview: widget.isReview,
          onDone: () => context.pop(),
        );
      case _Phase.quiz:
        return _buildQuiz();
    }
  }

  Widget _buildQuiz() {
    final total = widget.questions.length;
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 8, 16, 8),
          child: Row(
            children: [
              IconButton(
                tooltip: widget.isReview ? 'Leave review' : 'Leave lesson',
                icon: const Icon(Icons.close_rounded),
                onPressed: () async {
                  if (await _confirmExit() && mounted) context.pop();
                },
              ),
              Expanded(
                child: ProgressBar(
                  value: total == 0
                      ? 0
                      : (_index + (_answered ? 1 : 0)) / total,
                  semanticLabel: 'Lesson progress',
                  semanticValue: 'Question ${_index + 1} of $total',
                ),
              ),
              const SizedBox(width: 12),
              ExcludeSemantics(
                child: Text(
                  '${_index + 1}/$total',
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
              ),
            ],
          ),
        ),
        Expanded(
          child: QuestionView(
            question: _q,
            answered: _answered,
            selectedChoiceId: _selectedChoiceId,
            textController: _textController,
            onSelectChoice: (id) {
              _uiSound(Sfx.select);
              setState(() => _selectedChoiceId = id);
            },
          ),
        ),
        LessonBottomBar(
          answered: _answered,
          correct: _lastCorrect,
          canCheck: _canCheck && !_submitting,
          question: _q,
          chosenRationale: _chosenRationale(),
          onCheck: _check,
          onNext: _next,
          isLast: _index == total - 1,
          submitting: _submitting,
        ),
      ],
    );
  }

  String? _chosenRationale() {
    if (!_answered || _q.type.isStudentProduced) return null;
    for (final c in _q.choices) {
      if (c.id == _selectedChoiceId) return c.rationale;
    }
    return null;
  }
}
