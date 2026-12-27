import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/app_controller.dart';
import '../../app/feedback_effects.dart';
import '../../app/free_response_controller.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/free_response.dart';
import '../../domain/models/free_response_draft.dart';
import '../reference/reference_sheet_screen.dart';
import 'free_response_list_screen.dart';
import 'practice_clock.dart';
import 'task_bars.dart';
import 'task_parts.dart';
import 'task_sources.dart';

/// One free-response task. The student works (typing here or on paper, with
/// or without the clock), then opens the scoring guide, ticks the points they
/// earned and saves the total. The app never grades the writing itself.
class FreeResponseScreen extends ConsumerWidget {
  const FreeResponseScreen({super.key, required this.taskId});

  final String taskId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final data = ref.watch(appControllerProvider).valueOrNull;
    final drafts = ref.watch(freeResponseDraftsProvider).valueOrNull;
    if (data == null || drafts == null) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    final task = data.bundle.freeResponseTask(taskId);
    if (task == null) {
      return Scaffold(
        appBar: AppBar(title: const Text('Free response')),
        body: const Center(child: Text('This task is not available.')),
      );
    }
    final examId = data.bundle.exam.id;
    return _TaskPlayer(
      key: ValueKey('$examId/$taskId'),
      examId: examId,
      task: task,
      draft: drafts.get(examId, taskId),
    );
  }
}

class _TaskPlayer extends ConsumerStatefulWidget {
  const _TaskPlayer({
    super.key,
    required this.examId,
    required this.task,
    required this.draft,
  });

  final String examId;
  final FreeResponseTask task;

  /// The saved draft, read once when the screen opens.
  final FreeResponseDraft? draft;

  @override
  ConsumerState<_TaskPlayer> createState() => _TaskPlayerState();
}

class _TaskPlayerState extends ConsumerState<_TaskPlayer> {
  final Map<String, TextEditingController> _responses = {};
  Map<String, String> _lastTexts = const {};
  final Set<String> _marks = {};
  final Set<int> _openSources = {};
  final Set<String> _openAnswers = {};
  late final PracticeClock _clock;
  late final AppLifecycleListener _lifecycle;
  Timer? _saveSoon;
  bool _scoring = false;
  bool _saved = false;
  bool _saving = false;

  FreeResponseTask get _task => widget.task;

  @override
  void initState() {
    super.initState();
    final draft = widget.draft;
    for (final part in _task.parts) {
      final typed = draft?.responses[part.label] ?? '';
      final controller = TextEditingController(text: typed);
      controller.addListener(_onTyped);
      _responses[part.label] = controller;
    }
    _lastTexts = _texts;
    final now = ref.read(wallClockProvider);
    final runningOn = draft?.secondsRunningOn(now());
    _clock = PracticeClock(now: now, seconds: runningOn ?? draft?.seconds ?? 0);
    if (runningOn != null) _clock.start();
    if (draft != null) {
      _scoring = draft.scoring;
      // Marks made against another version of the guide do not carry over.
      if (draft.guide == _task.guideFingerprint) {
        _marks.addAll(draft.marks);
        _saved = draft.saved;
      }
    }
    _lifecycle = AppLifecycleListener(onInactive: _store);
  }

  @override
  void dispose() {
    _saveSoon?.cancel();
    _lifecycle.dispose();
    _clock.dispose();
    for (final c in _responses.values) {
      c.dispose();
    }
    super.dispose();
  }

  Map<String, String> get _texts => {
    for (final e in _responses.entries) e.key: e.value.text,
  };

  /// Controllers also report cursor moves; only a changed text matters.
  void _onTyped() {
    final texts = _texts;
    if (texts.entries.every((e) => _lastTexts[e.key] == e.value)) return;
    _lastTexts = texts;
    _saved = false;
    _storeSoon();
  }

  /// A save already due is left alone: put off at every key, it would never
  /// come for someone who types without a pause.
  void _storeSoon() {
    if (_saveSoon?.isActive ?? false) return;
    _saveSoon = Timer(const Duration(milliseconds: 600), _store);
  }

  /// Writes the draft now: at most a moment behind the typing, on leaving the
  /// screen, and when the app goes to the background.
  void _store() {
    _saveSoon?.cancel();
    final drafts = ref.read(freeResponseDraftsProvider.notifier);
    unawaited(drafts.save(_draft(saved: _saved)));
  }

  FreeResponseDraft _draft({required bool saved}) => FreeResponseDraft(
    examId: widget.examId,
    taskId: _task.id,
    responses: _texts,
    seconds: _clock.seconds,
    runningAt: _clock.running ? ref.read(wallClockProvider)() : null,
    scoring: _scoring,
    guide: _task.guideFingerprint,
    marks: {..._marks},
    saved: saved,
  );

  void _show({required bool scoring}) {
    FocusScope.of(context).unfocus();
    if (scoring) _clock.pause();
    setState(() => _scoring = scoring);
    _store();
  }

  void _mark(String mark) {
    ref.read(feedbackProvider).select();
    setState(() {
      if (!_marks.remove(mark)) _marks.add(mark);
      _saved = false;
    });
    _storeSoon();
  }

  Future<void> _saveScore() async {
    // A second tap can come before the button has been redrawn.
    if (_saving || _saved) return;
    setState(() => _saving = true);
    final earned = _task.earned(_marks);
    final scored = _draft(saved: true);
    final drafts = ref.read(freeResponseDraftsProvider.notifier);
    final outcome = await ref
        .read(appControllerProvider.notifier)
        .saveFreeResponseScore(task: _task, earned: earned);
    if (!mounted) {
      // Left during the save. The draft stored on leaving says "Not scored
      // yet", which is no longer true.
      unawaited(drafts.save(scored));
      return;
    }
    setState(() {
      _saving = false;
      // A row ticked during the save is not part of the saved score.
      _saved = setEquals(scored.marks, _marks);
    });
    _store();
    final levelUp = outcome?.leveledUp ?? false;
    ref.read(feedbackProvider).lessonComplete(levelUp: levelUp);
    final xp = outcome == null ? '' : ' +${outcome.xpGained} XP';
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(content: Text('Score saved: $earned of ${_task.points}.$xp')),
      );
  }

  Future<void> _startOver() async {
    final yes = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Start over?'),
        content: const Text(
          'This clears what you typed, your marks and the clock for this '
          'task. Saved scores stay.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Keep my work'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Clear it'),
          ),
        ],
      ),
    );
    if (yes != true || !mounted) return;
    for (final c in _responses.values) {
      c.clear();
    }
    _marks.clear();
    _openAnswers.clear();
    _saved = false;
    _clock.reset();
    _show(scoring: false);
  }

  Future<void> _showSources() async {
    final stimulus = _task.stimulus!;
    await showSourcesSheet(context, stimulus: stimulus, open: _openSources);
    // The sheet may have opened or closed documents the page also lists.
    if (mounted) setState(() {});
  }

  @override
  Widget build(BuildContext context) {
    final hasSources = _task.stimulus != null;
    final data = ref.watch(appControllerProvider).valueOrNull;
    final score = data?.progress.freeResponseScore(widget.examId, _task.id);
    return PopScope(
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop) return;
        _clock.pause(); // leaving stops the clock; a killed app does not
        _store();
      },
      child: Scaffold(
        appBar: AppBar(
          title: Text(_scoring ? 'Scoring guide' : 'Free response'),
          actions: const [ReferenceButton()],
        ),
        bottomNavigationBar: _scoring
            ? ScoreBar(
                earned: _task.earned(_marks),
                points: _task.points,
                previous: score,
                saved: _saved,
                onSave: _saving ? null : _saveScore,
                onDone: () => context.pop(),
              )
            : null,
        body: SafeArea(
          child: Column(
            children: [
              if (!_scoring || hasSources)
                TaskToolbar(
                  clock: _scoring ? null : _clock,
                  minutes: _task.minutes,
                  onSources: hasSources ? _showSources : null,
                ),
              Expanded(
                child: ListView(
                  // Each page is its own list, so each opens at its top.
                  key: ValueKey(_scoring),
                  padding: kPagePadding,
                  children: _scoring ? _scoringPage() : _workPage(),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  List<Widget> _workPage() {
    final stimulus = _task.stimulus;
    return [
      _TaskHeader(task: _task),
      Gap.m,
      const Text(
        'Original practice written for this app, not a released exam '
        'question. You mark your own work with the scoring guide at the end.',
        style: TextStyle(height: 1.4),
      ),
      if (_task.directions.isNotEmpty) ...[
        Gap.s,
        const SectionLabel('Directions'),
        Text(
          _task.directions,
          style: const TextStyle(fontSize: 15.5, height: 1.45),
        ),
      ],
      if (stimulus != null) ...[
        Gap.s,
        SectionLabel(stimulus.isSet ? (stimulus.title ?? 'Sources') : 'Source'),
        TaskSources(stimulus: stimulus, open: _openSources),
      ],
      Gap.s,
      SectionLabel(_task.parts.length == 1 ? 'Your task' : 'Questions'),
      for (final part in _task.parts)
        Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: PartToAnswer(
            task: _task,
            part: part,
            controller: _responses[part.label]!,
          ),
        ),
      Gap.s,
      FilledButton(
        key: const Key('frq-show-guide'),
        onPressed: () => _show(scoring: true),
        child: const Text('Show scoring guide'),
      ),
      Gap.s,
      Text(
        'Finish your response first: the guide gives the answers away.',
        textAlign: TextAlign.center,
        style: TextStyle(color: Theme.of(context).colorScheme.onSurfaceVariant),
      ),
      Gap.l,
    ];
  }

  List<Widget> _scoringPage() {
    final seconds = _clock.seconds;
    return [
      _TaskHeader(task: _task),
      Gap.m,
      AppCard(
        color: Theme.of(context).colorScheme.secondaryContainer,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'You mark your own work',
              style: Theme.of(context).textTheme.titleMedium,
            ),
            Gap.xs,
            const Text(
              'The app cannot grade writing. Read each row, look for it in '
              'your response, and tick it only if it is really there.',
              style: TextStyle(height: 1.4),
            ),
            if (seconds > 0) ...[
              Gap.s,
              Text(
                'Your time: ${clockText(seconds)} of ${_task.minutes} '
                'suggested minutes',
              ),
            ],
          ],
        ),
      ),
      Gap.m,
      for (final part in _task.parts)
        Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: PartToScore(
            task: _task,
            part: part,
            response: _responses[part.label]!.text,
            marks: _marks,
            onMark: _mark,
            answerOpen: _openAnswers.contains(part.label),
            onToggleAnswer: () => setState(() {
              if (!_openAnswers.remove(part.label)) {
                _openAnswers.add(part.label);
              }
            }),
          ),
        ),
      if (_task.tips.isNotEmpty) ...[
        const SectionLabel('Common mistakes'),
        for (final tip in _task.tips) _Tip(tip),
      ],
      Gap.s,
      TextButton.icon(
        onPressed: () => _show(scoring: false),
        icon: const Icon(Icons.edit_rounded, size: 20),
        label: const Text('Back to my response'),
      ),
      TextButton.icon(
        onPressed: _startOver,
        icon: const Icon(Icons.replay_rounded, size: 20),
        label: const Text('Start over'),
      ),
    ];
  }
}

/// The task's kind and title, and its time, points and calculator rule.
class _TaskHeader extends StatelessWidget {
  const _TaskHeader({required this.task});

  final FreeResponseTask task;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final calculator = task.calculator;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          task.kind,
          style: TextStyle(
            fontFamily: AppTheme.displayFont,
            fontWeight: FontWeight.w600,
            color: scheme.onSurfaceVariant,
          ),
        ),
        Text(
          task.title,
          style: const TextStyle(
            fontFamily: AppTheme.displayFont,
            fontWeight: FontWeight.w700,
            fontSize: 24,
            height: 1.2,
          ),
        ),
        Gap.s,
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            StatPill(
              icon: Icons.timer_outlined,
              value: '${task.minutes} min',
              color: AppTheme.domainPalette[3],
            ),
            StatPill(
              icon: Icons.star_outline_rounded,
              value: pointsText(task.points),
              color: AppTheme.seed,
            ),
            if (calculator != null)
              StatPill(
                icon: calculator
                    ? Icons.calculate_outlined
                    : Icons.do_not_disturb_alt_rounded,
                value: calculator ? 'Calculator' : 'No calculator',
                color: AppTheme.domainPalette[5],
              ),
          ],
        ),
      ],
    );
  }
}

class _Tip extends StatelessWidget {
  const _Tip(this.text);

  final String text;

  @override
  Widget build(BuildContext context) {
    final color = Theme.of(context).colorScheme.primary;
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(Icons.lightbulb_outline_rounded, size: 20, color: color),
          Gap.s,
          Expanded(child: Text(text, style: const TextStyle(height: 1.4))),
        ],
      ),
    );
  }
}
