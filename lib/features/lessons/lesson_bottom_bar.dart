import 'package:flutter/material.dart';

import '../../design/motion.dart';
import '../../design/theme.dart';
import '../../domain/models/question.dart';

/// The bar under a lesson question: "Check" before answering, then the
/// verdict, the explanation and "Continue" (or "Finish" on the last one).
class LessonBottomBar extends StatelessWidget {
  const LessonBottomBar({
    super.key,
    required this.answered,
    required this.correct,
    required this.canCheck,
    required this.question,
    required this.chosenRationale,
    required this.onCheck,
    required this.onNext,
    required this.isLast,
    required this.submitting,
  });

  final bool answered;
  final bool correct;
  final bool canCheck;
  final Question question;
  final String? chosenRationale;
  final VoidCallback onCheck;
  final VoidCallback onNext;
  final bool isLast;
  final bool submitting;

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.of(context);
    final tint = correct ? AppTheme.correct : AppTheme.incorrect;
    final color = correct ? colors.correct : colors.incorrect;
    final fill = correct ? colors.correctFill : colors.incorrectFill;
    final reduceMotion = context.reduceMotion;
    return AnimatedSize(
      duration: reduceMotion
          ? Duration.zero
          : const Duration(milliseconds: 200),
      alignment: Alignment.bottomCenter,
      child: Container(
        width: double.infinity,
        decoration: BoxDecoration(
          color: answered
              ? tint.withValues(alpha: 0.12)
              : Theme.of(context).colorScheme.surface,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
        ),
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (answered)
              // Long explanations (or large text) scroll inside the panel
              // instead of pushing the question off screen.
              ConstrainedBox(
                constraints: BoxConstraints(
                  maxHeight: MediaQuery.sizeOf(context).height * 0.42,
                ),
                child: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(
                            correct
                                ? Icons.check_circle_rounded
                                : Icons.cancel_rounded,
                            color: color,
                            size: 28,
                          ),
                          const SizedBox(width: 8),
                          Flexible(
                            child: Text(
                              correct ? 'Correct!' : 'Not quite',
                              style: TextStyle(
                                color: color,
                                fontFamily: AppTheme.displayFont,
                                fontWeight: FontWeight.w700,
                                fontSize: 21,
                              ),
                            ),
                          ),
                        ],
                      ),
                      Gap.s,
                      if (!correct && question.type.isStudentProduced)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 6),
                          child: Text(
                            'Answer: ${question.answer?.accepted.firstOrNull ?? ''}',
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                        ),
                      if (chosenRationale != null && !correct)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 6),
                          child: Text(chosenRationale!),
                        ),
                      Text(
                        question.explanation,
                        style: const TextStyle(height: 1.4),
                      ),
                    ],
                  ),
                ),
              ),
            if (answered) Gap.m,
            FilledButton(
              onPressed: submitting
                  ? null
                  : (answered ? onNext : (canCheck ? onCheck : null)),
              style: FilledButton.styleFrom(
                backgroundColor: answered ? fill : null,
                foregroundColor: answered ? Colors.white : null,
              ),
              child: submitting
                  ? const SizedBox(
                      height: 22,
                      width: 22,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        semanticsLabel: 'Saving',
                      ),
                    )
                  : Text(answered ? (isLast ? 'Finish' : 'Continue') : 'Check'),
            ),
          ],
        ),
      ),
    );
  }
}
