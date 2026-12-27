import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../features/achievements/achievements_screen.dart';
import '../features/diagnostic/diagnostic_screen.dart';
import '../features/free_response/free_response_list_screen.dart';
import '../features/free_response/free_response_screen.dart';
import '../features/home/home_screen.dart';
import '../features/lessons/lesson_screen.dart';
import '../features/onboarding/onboarding_screen.dart';
import '../features/practice/practice_screen.dart';
import '../features/practice/survival_screen.dart';
import '../features/progress/dashboard_screen.dart';
import '../features/progress/skills_screen.dart';
import '../features/reference/reference_sheet_screen.dart';
import '../features/review/review_screen.dart';
import '../features/rewards/avatar_screen.dart';
import '../features/rewards/chest_reveal_screen.dart';
import '../features/rewards/rewards_screen.dart';
import '../features/rewards/store_screen.dart';
import '../features/settings/about_screen.dart';
import '../features/settings/backup_screen.dart';
import '../features/settings/credits_screen.dart';
import '../features/settings/settings_screen.dart';
import '../features/test/timed_test_screen.dart';
import 'app_controller.dart';

/// The app router. Redirects to onboarding until a local profile exists.
final routerProvider = Provider<GoRouter>((ref) {
  final refresh = ValueNotifier<int>(0);
  ref.listen(appControllerProvider, (_, __) => refresh.value++);
  ref.onDispose(refresh.dispose);

  return GoRouter(
    initialLocation: '/home',
    refreshListenable: refresh,
    redirect: (context, state) {
      final async = ref.read(appControllerProvider);
      if (async.isLoading || async.hasError) return null;
      final onboarded = async.valueOrNull?.onboarded ?? false;
      final loc = state.matchedLocation;
      if (!onboarded && loc != '/onboarding') return '/onboarding';
      if (onboarded && loc == '/onboarding') return '/home';
      return null;
    },
    routes: [
      GoRoute(
        path: '/onboarding',
        builder: (context, state) => const OnboardingScreen(),
      ),
      GoRoute(path: '/home', builder: (context, state) => const HomeScreen()),
      GoRoute(
        path: '/lesson/:id',
        builder: (context, state) => LessonScreen(
          lessonId: state.pathParameters['id']!,
          reviewMode: state.uri.queryParameters['review'] == 'true',
        ),
      ),
      GoRoute(
        path: '/review',
        builder: (context, state) => const ReviewScreen(),
      ),
      GoRoute(
        path: '/practice/:mode',
        builder: (context, state) => PracticeScreen(
          mode: switch (state.pathParameters['mode']) {
            'all' => 'all',
            'smart' => 'smart',
            _ => 'unlocked',
          },
          focusSkill: state.uri.queryParameters['skill'],
        ),
      ),
      GoRoute(
        path: '/survival',
        builder: (context, state) => const SurvivalScreen(),
      ),
      GoRoute(
        path: '/test',
        builder: (context, state) => const TimedTestScreen(),
      ),
      GoRoute(
        path: '/free-response',
        builder: (context, state) => const FreeResponseListScreen(),
      ),
      GoRoute(
        path: '/free-response/:id',
        builder: (context, state) =>
            FreeResponseScreen(taskId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: '/reference',
        builder: (context, state) => const ReferenceSheetScreen(),
      ),
      GoRoute(
        path: '/skills',
        builder: (context, state) => const SkillsScreen(),
      ),
      GoRoute(
        path: '/dashboard',
        builder: (context, state) => const DashboardScreen(),
      ),
      GoRoute(
        path: '/diagnostic',
        builder: (context, state) => const DiagnosticScreen(),
      ),
      GoRoute(
        path: '/rewards',
        builder: (context, state) => const RewardsScreen(),
      ),
      GoRoute(
        path: '/chest',
        builder: (context, state) => const ChestRevealScreen(),
      ),
      GoRoute(path: '/store', builder: (context, state) => const StoreScreen()),
      GoRoute(
        path: '/avatar',
        builder: (context, state) => const AvatarScreen(),
      ),
      GoRoute(
        path: '/achievements',
        builder: (context, state) => const AchievementsScreen(),
      ),
      GoRoute(
        path: '/settings',
        builder: (context, state) => const SettingsScreen(),
      ),
      GoRoute(path: '/about', builder: (context, state) => const AboutScreen()),
      GoRoute(
        path: '/credits',
        builder: (context, state) => const CreditsScreen(),
      ),
      GoRoute(
        path: '/backup',
        builder: (context, state) => const BackupScreen(),
      ),
    ],
  );
});
