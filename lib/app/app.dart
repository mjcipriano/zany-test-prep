import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../design/theme.dart';
import '../design/widgets.dart';
import 'app_controller.dart';
import 'notification_route_handler.dart';
import 'router.dart';

/// Root widget. Themes the app from the stored profile and wires the router.
class ZanyTestPrepApp extends ConsumerWidget {
  const ZanyTestPrepApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final async = ref.watch(appControllerProvider);
    final themeMode = async.valueOrNull?.profile?.themeMode ?? ThemeMode.system;

    // While bootstrapping (loading content + storage), show a branded splash.
    if (async.isLoading) {
      return MaterialApp(
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light(),
        darkTheme: AppTheme.dark(),
        themeMode: themeMode,
        home: const _Splash(),
      );
    }
    if (async.hasError) {
      return MaterialApp(
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light(),
        darkTheme: AppTheme.dark(),
        home: Scaffold(
          body: Center(
            child: Padding(
              padding: kPagePadding,
              child: Text(
                'Could not load content.\n${async.error}',
                textAlign: TextAlign.center,
              ),
            ),
          ),
        ),
      );
    }

    final router = ref.watch(routerProvider);
    return MaterialApp.router(
      debugShowCheckedModeBanner: false,
      title: 'Zany Test Prep',
      theme: AppTheme.light(),
      darkTheme: AppTheme.dark(),
      themeMode: themeMode,
      routerConfig: router,
      // Tapped reminder notifications open Home or Quick Practice.
      builder: (context, child) => NotificationRouteHandler(
        router: router,
        child: _ExamLoadingCover(child: child ?? const SizedBox.shrink()),
      ),
    );
  }
}

/// Covers the app while another exam's content loads, so that nothing can be
/// started in the exam being left. A load too short to notice shows nothing.
class _ExamLoadingCover extends ConsumerWidget {
  const _ExamLoadingCover({required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final examId = ref.watch(examLoadingProvider);
    return Stack(
      fit: StackFit.expand,
      children: [
        child,
        if (examId != null)
          TweenAnimationBuilder<double>(
            tween: Tween(begin: 0, end: 1),
            duration: const Duration(milliseconds: 400),
            curve: const Interval(0.4, 1),
            builder: (context, opacity, cover) =>
                Opacity(opacity: opacity, child: cover),
            child: Stack(
              alignment: Alignment.center,
              children: [
                const BlockSemantics(
                  child: ModalBarrier(
                    dismissible: false,
                    color: Colors.black54,
                  ),
                ),
                _LoadingCard(
                  name:
                      ref
                          .read(appControllerProvider)
                          .valueOrNull
                          ?.exams
                          .where((e) => e.id == examId)
                          .firstOrNull
                          ?.name ??
                      'exam',
                ),
              ],
            ),
          ),
      ],
    );
  }
}

class _LoadingCard extends StatelessWidget {
  const _LoadingCard({required this.name});

  final String name;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: kPagePadding,
      child: AppCard(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const CircularProgressIndicator(),
            Gap.m,
            Semantics(
              liveRegion: true,
              child: Text(
                'Loading $name…',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.titleMedium,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _Splash extends StatelessWidget {
  const _Splash();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const ZanyMark(size: 120),
            Gap.m,
            Text(
              'Zany Test Prep',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
            Gap.l,
            const SizedBox(
              width: 160,
              child: LinearProgressIndicator(
                minHeight: 8,
                borderRadius: BorderRadius.all(Radius.circular(4)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
