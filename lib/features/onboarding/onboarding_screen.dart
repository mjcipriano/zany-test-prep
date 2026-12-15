import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/app_controller.dart';
import '../../app/feedback_effects.dart';
import '../../core/notifications/reminder_scheduler.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/exam.dart';
import '../../domain/models/reminder_settings.dart';
import '../settings/reminders_section.dart';

/// Multi-step onboarding: welcome -> offline -> exam -> plan (daily goal +
/// optional test date + optional daily reminder) -> placement check offer.
///
/// The last step offers the short placement check ("Take the quick check",
/// which finishes onboarding and opens `/diagnostic`) or skips it ("Start
/// learning"; Home keeps offering it until taken or dismissed).
class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});

  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  final _controller = PageController();
  int _page = 0;
  String _examId = kDefaultExamId;
  int _goalMinutes = 10;
  DateTime? _targetDate;
  ReminderSettings _reminders = const ReminderSettings();
  bool _reminderBlocked = false;
  bool _submitting = false;

  static const _pageCount = 5;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _next() {
    if (_page < _pageCount - 1) {
      _controller.nextPage(
        duration: context.reduceMotion
            ? const Duration(milliseconds: 1)
            : const Duration(milliseconds: 350),
        curve: Curves.easeOutCubic,
      );
    } else {
      _finish();
    }
  }

  Future<void> _finish({bool takeCheck = false}) async {
    // Captured up front: this screen is unmounted as soon as the router sees
    // onboarding complete.
    final router = GoRouter.of(context);
    setState(() => _submitting = true);
    try {
      await ref
          .read(appControllerProvider.notifier)
          .completeOnboarding(
            examId: _examId,
            dailyGoalMinutes: _goalMinutes,
            targetTestDate: _targetDate,
            reminders: _reminders,
          );
      // Router redirects to /home once onboarded flips to true; the check
      // replaces that with the placement quiz for the chosen exam.
      if (takeCheck) router.go('/diagnostic');
    } catch (e) {
      if (!mounted) return;
      setState(() => _submitting = false);
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(SnackBar(content: Text('Could not load that exam: $e')));
    }
  }

  /// Turning the reminder on asks for the notification permission right
  /// away; if it's denied the offer stays off and explains how to allow it.
  Future<void> _setReminder(bool on) async {
    if (!on) {
      setState(() {
        _reminders = _reminders.copyWith(enabled: false);
        _reminderBlocked = false;
      });
      return;
    }
    final granted = await ref
        .read(notificationGatewayProvider)
        .requestPermission();
    if (!mounted) return;
    setState(() {
      _reminders = _reminders.copyWith(enabled: granted);
      _reminderBlocked = !granted;
    });
  }

  ExamInfo? _examInfo(List<ExamInfo> exams) {
    for (final e in exams) {
      if (e.id == _examId) return e;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    final exams =
        ref.watch(appControllerProvider).valueOrNull?.exams ?? const [];
    // Default to the first shipped exam if the usual default isn't available.
    if (exams.isNotEmpty && !exams.any((e) => e.id == _examId)) {
      _examId = exams.first.id;
    }
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
              child: Semantics(
                label: 'Step ${_page + 1} of $_pageCount',
                excludeSemantics: true,
                child: Row(
                  children: List.generate(_pageCount, (i) {
                    final active = i <= _page;
                    return Expanded(
                      child: AnimatedContainer(
                        duration: context.reduceMotion
                            ? Duration.zero
                            : const Duration(milliseconds: 250),
                        height: 8,
                        margin: const EdgeInsets.symmetric(horizontal: 3),
                        decoration: BoxDecoration(
                          color: active
                              ? Theme.of(context).colorScheme.primary
                              : Theme.of(
                                  context,
                                ).colorScheme.surfaceContainerHighest,
                          borderRadius: BorderRadius.circular(4),
                        ),
                      ),
                    );
                  }),
                ),
              ),
            ),
            Expanded(
              child: PageView(
                controller: _controller,
                physics: const NeverScrollableScrollPhysics(),
                onPageChanged: (i) => setState(() => _page = i),
                children: [
                  _Welcome(),
                  _OfflineNote(),
                  _ExamStep(
                    exams: exams,
                    selected: _examId,
                    onSelect: (id) {
                      if (id != _examId) ref.read(feedbackProvider).select();
                      setState(() => _examId = id);
                    },
                  ),
                  _GoalStep(
                    selected: _goalMinutes,
                    onSelect: (m) {
                      if (m != _goalMinutes) {
                        ref.read(feedbackProvider).select();
                      }
                      setState(() => _goalMinutes = m);
                    },
                    date: _targetDate,
                    onPickDate: (d) => setState(() => _targetDate = d),
                    reminderOffer: ReminderOffer(
                      settings: _reminders,
                      blocked: _reminderBlocked,
                      onToggle: _setReminder,
                      onTime: (m) => setState(
                        () => _reminders = _reminders.copyWith(minutesOfDay: m),
                      ),
                    ),
                  ),
                  _PlacementStep(exam: _examInfo(exams)),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(20),
              child: _page == _pageCount - 1
                  ? Column(
                      mainAxisSize: MainAxisSize.min,
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        FilledButton.icon(
                          onPressed: _submitting
                              ? null
                              : () => _finish(takeCheck: true),
                          icon: const Icon(Icons.explore_rounded),
                          label: const Text('Take the quick check'),
                        ),
                        Gap.s,
                        OutlinedButton(
                          onPressed: _submitting ? null : _finish,
                          child: const Text('Start learning'),
                        ),
                      ],
                    )
                  : FilledButton(
                      onPressed: _submitting ? null : _next,
                      child: const Text('Continue'),
                    ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Welcome extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return _StepScaffold(
      title: 'Welcome to Zany Test Prep',
      body:
          'Short, game-like lessons that make studying for the SAT, the ACT or '
          'an AP exam feel less like a chore. Earn XP, build streaks, and '
          'master one skill at a time.',
      accent: scheme.primary,
    );
  }
}

class _OfflineNote extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return const _StepScaffold(
      icon: Icons.wifi_off_rounded,
      title: 'Works completely offline',
      body:
          'Everything you need is on your device. No account, no login, and no '
          'internet required. Your progress is saved locally and stays private.',
      accent: AppTheme.correct,
    );
  }
}

class _ExamStep extends StatelessWidget {
  const _ExamStep({
    required this.exams,
    required this.selected,
    required this.onSelect,
  });
  final List<ExamInfo> exams;
  final String selected;
  final ValueChanged<String> onSelect;

  @override
  Widget build(BuildContext context) {
    return _StepScaffold(
      icon: Icons.menu_book_rounded,
      title: 'Choose your exam',
      body:
          'Pick the test you are preparing for. You can switch exams any time '
          'by tapping the exam name on Home, and your XP and streak carry '
          'across.',
      accent: Theme.of(context).colorScheme.primary,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          for (final (group, members) in ExamInfo.grouped(exams)) ...[
            // A heading per family of exams keeps a long list easy to scan.
            if (group.isNotEmpty) _GroupHeading(group),
            for (final exam in members)
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: _ChoiceTile(
                  label: exam.name,
                  // An AP course's short name already says what it is, so
                  // its tile carries only the tagline and stays compact.
                  subtitle: exam.tagline.isNotEmpty
                      ? (exam.displayName.startsWith('AP ')
                            ? exam.tagline
                            : '${exam.displayName} — ${exam.tagline}')
                      : (exam.displayName != exam.name
                            ? exam.displayName
                            : 'Prepare for the ${exam.name}'),
                  selected: selected == exam.id,
                  onTap: () => onSelect(exam.id),
                ),
              ),
          ],
          if (exams.isEmpty)
            const _ChoiceTile(
              label: 'SAT',
              subtitle: 'Digital SAT — Reading, Writing & Math',
              selected: true,
              onTap: _noop,
            ),
        ],
      ),
    );
  }

  static void _noop() {}
}

/// A small heading above a run of related choices.
class _GroupHeading extends StatelessWidget {
  const _GroupHeading(this.text);
  final String text;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.fromLTRB(4, 12, 4, 8),
      child: Semantics(
        header: true,
        child: Text(
          text,
          style: TextStyle(
            fontFamily: AppTheme.displayFont,
            fontSize: 15,
            fontWeight: FontWeight.w700,
            color: scheme.onSurfaceVariant,
          ),
        ),
      ),
    );
  }
}

class _GoalStep extends StatelessWidget {
  const _GoalStep({
    required this.selected,
    required this.onSelect,
    required this.date,
    required this.onPickDate,
    required this.reminderOffer,
  });
  final int selected;
  final ValueChanged<int> onSelect;
  final DateTime? date;
  final ValueChanged<DateTime?> onPickDate;
  final Widget reminderOffer;

  @override
  Widget build(BuildContext context) {
    return _StepScaffold(
      icon: Icons.flag_rounded,
      title: 'Pick a daily goal',
      body:
          'How many minutes do you want to practice each day? You can change '
          'this anytime in Settings.',
      accent: AppTheme.streak,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final m in const [5, 10, 15])
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: _ChoiceTile(
                label: '$m minutes a day',
                subtitle: m == 5
                    ? 'Casual'
                    : m == 10
                    ? 'Regular (recommended)'
                    : 'Serious',
                selected: selected == m,
                onTap: () => onSelect(m),
              ),
            ),
          Gap.s,
          _DatePicker(date: date, onPick: onPickDate),
          Gap.m,
          reminderOffer,
        ],
      ),
    );
  }
}

/// Optional target test date (part of the daily-goal step).
class _DatePicker extends StatelessWidget {
  const _DatePicker({required this.date, required this.onPick});
  final DateTime? date;
  final ValueChanged<DateTime?> onPick;

  @override
  Widget build(BuildContext context) {
    final d = date;
    return Row(
      children: [
        Expanded(
          child: Text(
            'Test date (optional)',
            style: Theme.of(context).textTheme.titleSmall?.copyWith(
              fontFamily: AppTheme.displayFont,
              fontWeight: FontWeight.w700,
            ),
          ),
        ),
        TextButton.icon(
          onPressed: () async {
            final now = DateTime.now();
            final picked = await showDatePicker(
              context: context,
              initialDate: d ?? now.add(const Duration(days: 60)),
              firstDate: now,
              lastDate: now.add(const Duration(days: 365 * 2)),
            );
            if (picked != null) onPick(picked);
          },
          icon: const Icon(Icons.calendar_today_rounded, size: 18),
          label: Text(
            d == null
                ? 'Pick a date'
                : '${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}',
          ),
        ),
        if (d != null)
          IconButton(
            tooltip: 'Clear date',
            onPressed: () => onPick(null),
            icon: const Icon(Icons.close_rounded, size: 18),
          ),
      ],
    );
  }
}

/// The last step: offers the short placement check for the chosen exam.
class _PlacementStep extends StatelessWidget {
  const _PlacementStep({required this.exam});
  final ExamInfo? exam;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final name = exam?.name ?? 'your exam';
    return _StepScaffold(
      icon: Icons.explore_rounded,
      title: 'Find your starting point',
      body:
          'Answer 12 quick questions from across the $name so we can see '
          'what you already know and recommend what to study first.',
      accent: scheme.tertiary,
      child: const Column(
        children: [
          _Bullet(icon: Icons.timer_outlined, text: 'About 3 minutes'),
          _Bullet(
            icon: Icons.sentiment_satisfied_alt_rounded,
            text: 'No XP at stake and no penalties: just your best guess',
          ),
          _Bullet(
            icon: Icons.skip_next_rounded,
            text: 'Optional: skip it now and take it later from Home',
          ),
        ],
      ),
    );
  }
}

class _Bullet extends StatelessWidget {
  const _Bullet({required this.icon, required this.text});
  final IconData icon;
  final String text;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, color: scheme.tertiary, size: 22),
          Gap.s,
          Expanded(
            child: Text(text, style: Theme.of(context).textTheme.bodyLarge),
          ),
        ],
      ),
    );
  }
}

class _StepScaffold extends StatelessWidget {
  const _StepScaffold({
    this.icon,
    required this.title,
    required this.body,
    required this.accent,
    this.child,
  });

  final IconData? icon;
  final String title;
  final String body;
  final Color accent;
  final Widget? child;

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Gap.l,
          // The first step shows the app's mark; the rest an icon tile.
          icon == null
              ? const ZanyMark(size: 112)
              : IconBadge(icon: icon!, color: accent, size: 88),
          Gap.l,
          Text(
            title,
            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
              fontFamily: AppTheme.displayFont,
              fontWeight: FontWeight.w700,
            ),
          ),
          Gap.s,
          Text(
            body,
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
              color: Theme.of(context).colorScheme.onSurfaceVariant,
            ),
          ),
          if (child != null) ...[Gap.l, child!],
        ],
      ),
    );
  }
}

class _ChoiceTile extends StatelessWidget {
  const _ChoiceTile({
    required this.label,
    required this.subtitle,
    required this.selected,
    required this.onTap,
  });

  final String label;
  final String subtitle;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    // Announced as a selectable option ("SAT, selected").
    return Semantics(
      selected: selected,
      inMutuallyExclusiveGroup: true,
      child: AppCard(
        onTap: onTap,
        color: selected ? scheme.primaryContainer : null,
        borderColor: selected ? scheme.primary : null,
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    label,
                    style: const TextStyle(
                      fontFamily: AppTheme.displayFont,
                      fontWeight: FontWeight.w700,
                      fontSize: 16,
                    ),
                  ),
                  Text(
                    subtitle,
                    style: TextStyle(color: scheme.onSurfaceVariant),
                  ),
                ],
              ),
            ),
            Icon(
              selected
                  ? Icons.check_circle_rounded
                  : Icons.radio_button_unchecked_rounded,
              color: selected ? scheme.primary : scheme.outline,
            ),
          ],
        ),
      ),
    );
  }
}

/// The onboarding offer of a daily study reminder (off by default).
class ReminderOffer extends StatelessWidget {
  const ReminderOffer({
    super.key,
    required this.settings,
    required this.blocked,
    required this.onToggle,
    required this.onTime,
  });

  final ReminderSettings settings;

  /// The notification permission was denied.
  final bool blocked;
  final ValueChanged<bool> onToggle;
  final ValueChanged<int> onTime;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AppCard(
      color: settings.enabled ? scheme.primaryContainer : null,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SwitchListTile(
            contentPadding: EdgeInsets.zero,
            secondary: const Icon(Icons.notifications_active_rounded),
            title: const Text(
              'Want a daily reminder?',
              style: TextStyle(
                fontFamily: AppTheme.displayFont,
                fontWeight: FontWeight.w700,
              ),
            ),
            subtitle: const Text(
              'A friendly daily ping, plus a heads-up if your streak is '
              'at risk. Change it anytime in Settings.',
            ),
            value: settings.enabled,
            onChanged: onToggle,
          ),
          if (settings.enabled)
            Row(
              children: [
                const Icon(Icons.schedule_rounded),
                Gap.s,
                const Expanded(child: Text('Remind me at')),
                OutlinedButton(
                  key: const ValueKey('onboarding-reminder-time'),
                  // The theme's full-width button size doesn't fit in a Row.
                  style: OutlinedButton.styleFrom(
                    minimumSize: const Size(96, 44),
                  ),
                  onPressed: () async {
                    final m = await pickReminderTime(
                      context,
                      settings.minutesOfDay,
                    );
                    if (m != null) onTime(m);
                  },
                  child: Text(
                    formatReminderTime(context, settings.minutesOfDay),
                  ),
                ),
              ],
            ),
          if (blocked) ...[Gap.s, const NotificationsBlockedNote()],
        ],
      ),
    );
  }
}
