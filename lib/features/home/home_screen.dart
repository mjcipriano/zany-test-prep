import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../app/all_questions.dart';
import '../../app/app_controller.dart';
import '../../app/reference_providers.dart';
import '../../design/theme.dart';
import '../../domain/models/exam.dart';
import '../../domain/models/progress.dart';
import '../../domain/services/leveling.dart';
import '../../domain/services/recommendation_engine.dart';
import '../../domain/services/review_engine.dart';
import '../../domain/services/streak_engine.dart';
import '../../domain/services/unlock_engine.dart';
import 'exam_switcher.dart';
import 'home_cards.dart';
import 'home_hero.dart';
import 'quick_actions.dart';
import 'skill_path.dart';

/// Home: today's stats, what to do next, the practice shortcuts and the
/// learning path (one card per skill, grouped by exam section).
class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final data = ref.watch(appControllerProvider).valueOrNull;
    if (data == null || data.profile == null) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    final bundle = data.bundle;
    final hasReference =
        ref.watch(examReferenceProvider).valueOrNull?.sheetId != null;
    final progress = data.progress;
    final game = progress.game;
    const level = LevelEngine();
    const unlock = UnlockEngine();
    final now = DateTime.now();

    final totalXp = game.totalXp;
    final shownStreak = const StreakEngine().displayedStreak(
      lastActiveDay: game.lastActiveDay,
      currentStreak: game.currentStreak,
      today: now,
    );
    final dailyXp = game.dailyDay == dayKey(now) ? game.dailyXp : 0;
    final suggested = unlock.suggestNext(bundle, progress);
    // Asking here starts loading the practice bank, which nothing on this
    // page waits for.
    final all =
        ref.watch(allQuestionsProvider(bundle.exam.id)).valueOrNull ?? bundle;
    final reviewCount = const ReviewEngine().dueCount(progress, bundle: all);
    final recommendation = const RecommendationEngine().recommend(
      all,
      progress,
      now: now,
    );

    return Scaffold(
      appBar: _HomeAppBar(
        examName: bundle.exam.name,
        examId: bundle.exam.id,
        exams: data.exams,
        unopenedChests: game.unopenedChests,
        onSwitchExam: (id) async {
          final messenger = ScaffoldMessenger.of(context);
          final exam = data.exams.firstWhere((e) => e.id == id);
          await ref.read(appControllerProvider.notifier).switchExam(id);
          messenger
            ..hideCurrentSnackBar()
            ..showSnackBar(
              SnackBar(content: Text('Switched to the ${exam.phrase}.')),
            );
        },
      ),
      // A lazy list: only the cards near the viewport are built. Keyed by
      // exam so a switch starts the new exam's path from the top.
      body: ListView(
        key: ValueKey('home-list-${bundle.exam.id}'),
        padding: kPagePadding,
        children: [
          HomeHero(
            level: level.levelForXp(totalXp),
            xp: totalXp,
            xpIntoLevel: level.xpIntoLevel(totalXp),
            xpForNext: level.xpForNextLevel(totalXp),
            streak: shownStreak,
            dailyXp: dailyXp,
            goalXp: data.profile!.dailyGoalXp,
          ),
          Gap.m,
          if (!game.diagnosticDoneFor(bundle.exam.id)) ...[
            PlacementCard(
              onSkip: () =>
                  ref.read(appControllerProvider.notifier).skipDiagnostic(),
            ),
            Gap.s,
          ],
          if (recommendation != null) ...[
            RecommendedCard(recommendation: recommendation, bundle: bundle),
            Gap.s,
          ],
          if (suggested != null) ...[
            ContinueCard(
              lesson: suggested,
              bundle: bundle,
              done: progress.isLessonCompleted(suggested.id),
            ),
            Gap.s,
          ],
          Gap.s,
          QuickActions(
            actions: [
              QuickAction(
                icon: Icons.refresh_rounded,
                label: 'Review',
                color: AppTheme.incorrect,
                badge: reviewCount > 0 ? '$reviewCount' : null,
                semanticLabel: reviewCount > 0
                    ? 'Review, $reviewCount due'
                    : 'Review, nothing due',
                onTap: reviewCount > 0 ? () => context.push('/review') : null,
              ),
              QuickAction(
                icon: Icons.insights_rounded,
                label: 'Skills',
                color: AppTheme.domainPalette[3],
                onTap: () => context.push('/skills'),
              ),
              QuickAction(
                icon: Icons.auto_awesome_rounded,
                label: 'Smart Practice',
                color: AppTheme.seed,
                onTap: () => context.push('/practice/smart'),
              ),
              QuickAction(
                icon: Icons.explore_rounded,
                label: 'Placement check',
                color: AppTheme.domainPalette[2],
                onTap: () => context.push('/diagnostic'),
              ),
              QuickAction(
                icon: Icons.shuffle_rounded,
                label: 'Quick Practice',
                color: AppTheme.correct,
                onTap: () => context.push('/practice/unlocked'),
              ),
              QuickAction(
                icon: Icons.whatshot_rounded,
                label: 'Challenge',
                color: AppTheme.streak,
                onTap: () => context.push('/practice/all'),
              ),
              QuickAction(
                icon: Icons.bolt_rounded,
                label: game.survivalBest > 0
                    ? 'Survival · ${game.survivalBest}'
                    : 'Survival',
                color: AppTheme.xpGold,
                semanticLabel: game.survivalBest > 0
                    ? 'Survival, best ${game.survivalBest}'
                    : null,
                onTap: () => context.push('/survival'),
              ),
              QuickAction(
                icon: Icons.timer_rounded,
                label: 'Practice Test',
                color: AppTheme.domainPalette[5],
                onTap: () => context.push('/test'),
              ),
              if (hasReference)
                QuickAction(
                  icon: Icons.functions_rounded,
                  label: 'Reference sheet',
                  color: AppTheme.domainPalette[4],
                  onTap: () => context.push('/reference'),
                ),
            ],
          ),
          if (bundle.freeResponse.isNotEmpty) ...[
            Gap.m,
            FreeResponseCard(bundle: bundle, progress: progress),
          ],
          for (final (i, domain) in bundle.domainIds.indexed)
            ..._domainPath(
              title: bundle.domainName(domain),
              color: AppTheme.domainColor(i),
              units: groupIntoUnits(bundle.lessonsForDomain(domain)),
              data: data,
              unlock: unlock,
            ),
          Gap.xl,
        ],
      ),
    );
  }

  /// A domain's heading followed by one card per skill, as separate list
  /// children so the list can build them lazily.
  List<Widget> _domainPath({
    required String title,
    required Color color,
    required List<SkillUnit> units,
    required AppData data,
    required UnlockEngine unlock,
  }) {
    final lessons = [for (final u in units) ...u.lessons];
    final sections = sectionHeadings(data.bundle, units);
    return [
      Gap.l,
      DomainHeader(
        title: title,
        color: color,
        completed: lessons
            .where((l) => data.progress.isLessonCompleted(l.id))
            .length,
        total: lessons.length,
      ),
      for (final (i, unit) in units.indexed) ...[
        if (sections[i] != null) SectionHeading(sections[i]!),
        Padding(
          padding: const EdgeInsets.only(bottom: 10),
          child: SkillUnitCard(
            unit: unit,
            bundle: data.bundle,
            progress: data.progress,
            color: color,
            unlock: unlock,
          ),
        ),
      ],
    ];
  }
}

class _HomeAppBar extends StatelessWidget implements PreferredSizeWidget {
  const _HomeAppBar({
    required this.examName,
    required this.examId,
    required this.exams,
    required this.unopenedChests,
    required this.onSwitchExam,
  });

  final String examName;
  final String examId;
  final List<ExamInfo> exams;
  final int unopenedChests;
  final ValueChanged<String> onSwitchExam;

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final chests = unopenedChests;
    // With more than one exam shipped, the title is the exam switcher and
    // the exam name carries a caret to say so.
    final canSwitch = exams.length > 1;
    final name = Text(
      'Zany Test Prep',
      overflow: TextOverflow.ellipsis,
      maxLines: 1,
      // One step smaller when the chip also has to hold the caret.
      style: TextStyle(
        fontWeight: FontWeight.w700,
        fontSize: canSwitch ? 18 : 20,
      ),
    );
    final exam = Text(
      examName,
      maxLines: 1,
      style: TextStyle(
        fontFamily: AppTheme.displayFont,
        fontSize: 12,
        fontWeight: FontWeight.w700,
        color: scheme.onPrimaryContainer,
      ),
    );
    // A short exam name ("SAT") sits beside the title as a chip: at 20sp
    // (one step under the app-bar default) the whole title still fits beside
    // it and the three actions on a 360dp phone, and at large text sizes the
    // title ellipsizes rather than overflowing. A longer one ("AP Calc AB")
    // goes on a second line, shrinking to fit the bar if the text is large.
    final inline = examName.length <= 4;
    final Widget title = inline
        ? Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Flexible(child: name),
              SizedBox(width: canSwitch ? 6 : 8),
              Container(
                padding: EdgeInsets.fromLTRB(8, 2, canSwitch ? 2 : 8, 2),
                decoration: BoxDecoration(
                  color: scheme.primaryContainer,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    exam,
                    if (canSwitch)
                      Icon(
                        Icons.arrow_drop_down_rounded,
                        size: 16,
                        color: scheme.onPrimaryContainer,
                      ),
                  ],
                ),
              ),
            ],
          )
        : FittedBox(
            fit: BoxFit.scaleDown,
            alignment: Alignment.centerLeft,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                const Text(
                  'Zany Test Prep',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 18),
                ),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      examName,
                      style: TextStyle(
                        fontFamily: AppTheme.displayFont,
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: scheme.primary,
                      ),
                    ),
                    if (canSwitch)
                      Icon(
                        Icons.arrow_drop_down_rounded,
                        size: 16,
                        color: scheme.primary,
                      ),
                  ],
                ),
              ],
            ),
          );
    return AppBar(
      title: canSwitch
          ? ExamSwitcher(
              exams: exams,
              currentId: examId,
              onPicked: onSwitchExam,
              child: title,
            )
          : title,
      // Rewards and Settings stay one tap away; Progress and Achievements
      // live in the overflow menu so the title fits on 360dp phones.
      actions: [
        IconButton(
          tooltip: chests > 0
              ? 'Rewards, $chests chest${chests == 1 ? '' : 's'} to open'
              : 'Rewards',
          onPressed: () => context.push('/rewards'),
          icon: Badge(
            isLabelVisible: chests > 0,
            // The tooltip already says how many chests.
            label: ExcludeSemantics(child: Text('$chests')),
            child: const Icon(Icons.card_giftcard_rounded),
          ),
        ),
        IconButton(
          tooltip: 'Settings',
          onPressed: () => context.push('/settings'),
          icon: const Icon(Icons.settings_rounded),
        ),
        PopupMenuButton<String>(
          key: const Key('home-more-menu'),
          tooltip: 'More',
          icon: const Icon(Icons.more_vert_rounded),
          onSelected: (route) => context.push(route),
          itemBuilder: (context) => const [
            PopupMenuItem(
              value: '/dashboard',
              child: ListTile(
                leading: Icon(Icons.bar_chart_rounded),
                title: Text('Progress'),
                contentPadding: EdgeInsets.zero,
              ),
            ),
            PopupMenuItem(
              value: '/achievements',
              child: ListTile(
                leading: Icon(Icons.emoji_events_rounded),
                title: Text('Achievements'),
                contentPadding: EdgeInsets.zero,
              ),
            ),
          ],
        ),
      ],
    );
  }
}
