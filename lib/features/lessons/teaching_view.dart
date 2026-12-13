import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/lesson.dart';

/// A paged mini-lesson (2-5 screens) shown before a lesson's questions, ending
/// in a "Start" button. Single-screen teaching cards page as one screen.
class TeachingView extends StatefulWidget {
  const TeachingView({
    super.key,
    required this.title,
    required this.card,
    required this.onStart,
    required this.onClose,
  });

  final String title;
  final TeachingCard card;
  final VoidCallback onStart;
  final VoidCallback onClose;

  @override
  State<TeachingView> createState() => _TeachingViewState();
}

class _TeachingViewState extends State<TeachingView> {
  final _controller = PageController();
  int _page = 0;

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final screens = widget.card.screens;
    final isLast = _page >= screens.length - 1;
    final reduceMotion = context.reduceMotion;
    final pageTurn = reduceMotion
        ? const Duration(milliseconds: 1)
        : const Duration(milliseconds: 250);
    return Column(
      children: [
        Row(
          children: [
            IconButton(
              tooltip: 'Close',
              icon: const Icon(Icons.close_rounded),
              onPressed: widget.onClose,
            ),
            Expanded(
              child: Text(
                widget.title,
                style: Theme.of(context).textTheme.titleSmall?.copyWith(
                  color: scheme.primary,
                  fontFamily: AppTheme.displayFont,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
            if (screens.length > 1)
              Padding(
                padding: const EdgeInsets.only(right: 16),
                child: Semantics(
                  label: 'Page ${_page + 1} of ${screens.length}',
                  excludeSemantics: true,
                  child: Text(
                    '${_page + 1}/${screens.length}',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                ),
              ),
          ],
        ),
        Expanded(
          child: PageView.builder(
            controller: _controller,
            itemCount: screens.length,
            onPageChanged: (i) => setState(() => _page = i),
            itemBuilder: (context, i) => _ScreenView(screen: screens[i]),
          ),
        ),
        if (screens.length > 1)
          // Page dots repeat the "Page 1 of 4" label above: decorative.
          ExcludeSemantics(
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                for (var i = 0; i < screens.length; i++)
                  AnimatedContainer(
                    duration: reduceMotion
                        ? Duration.zero
                        : const Duration(milliseconds: 200),
                    margin: const EdgeInsets.symmetric(horizontal: 3),
                    width: i == _page ? 18 : 7,
                    height: 7,
                    decoration: BoxDecoration(
                      color: i == _page
                          ? scheme.primary
                          : scheme.surfaceContainerHighest,
                      borderRadius: BorderRadius.circular(4),
                    ),
                  ),
              ],
            ),
          ),
        Padding(
          padding: kPagePadding,
          child: Row(
            children: [
              if (_page > 0)
                Expanded(
                  child: OutlinedButton(
                    onPressed: () => _controller.previousPage(
                      duration: pageTurn,
                      curve: Curves.easeOut,
                    ),
                    child: const Text('Back'),
                  ),
                ),
              if (_page > 0) Gap.m,
              Expanded(
                flex: 2,
                child: FilledButton(
                  onPressed: isLast
                      ? widget.onStart
                      : () => _controller.nextPage(
                          duration: pageTurn,
                          curve: Curves.easeOut,
                        ),
                  child: Text(isLast ? 'Start' : 'Next'),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _ScreenView extends StatelessWidget {
  const _ScreenView({required this.screen});
  final TeachingScreen screen;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return ListView(
      padding: kPagePadding,
      children: [
        Text(
          screen.title,
          style: Theme.of(context).textTheme.headlineSmall?.copyWith(
            fontFamily: AppTheme.displayFont,
            fontWeight: FontWeight.w700,
          ),
        ),
        Gap.m,
        Text(screen.body, style: const TextStyle(fontSize: 16, height: 1.5)),
        if (screen.keyPoints.isNotEmpty) ...[
          Gap.l,
          AppCard(
            color: scheme.primaryContainer,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Key points',
                  style: TextStyle(
                    fontFamily: AppTheme.displayFont,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                Gap.s,
                ...screen.keyPoints.map(
                  (k) => Padding(
                    padding: const EdgeInsets.only(bottom: 6),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Padding(
                          padding: const EdgeInsets.only(top: 1, right: 8),
                          child: Icon(
                            Icons.check_circle_rounded,
                            size: 18,
                            color: scheme.primary,
                          ),
                        ),
                        Expanded(child: _KeyPoint(k)),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
        if (screen.workedExample != null) ...[
          Gap.m,
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Example',
                  style: TextStyle(
                    fontFamily: AppTheme.displayFont,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                Gap.s,
                Text(
                  screen.workedExample!,
                  style: const TextStyle(fontSize: 15.5, height: 1.4),
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }
}

/// One key point. A short lead-in before a colon ("Slope: rise over run") is
/// set in bold so a list of points can be scanned by its terms.
class _KeyPoint extends StatelessWidget {
  const _KeyPoint(this.text);
  final String text;

  /// Where the lead-in ends, or -1 when the point has none: a colon followed
  /// by a space within the first 44 characters, with no sentence break,
  /// equation or bracket before it.
  static int leadEnd(String text) {
    final at = text.indexOf(': ');
    if (at < 2 || at > 44 || at + 2 >= text.length) return -1;
    final lead = text.substring(0, at);
    if (RegExp(r'[.;=()\[\]→]').hasMatch(lead)) return -1;
    return at;
  }

  @override
  Widget build(BuildContext context) {
    final at = leadEnd(text);
    if (at < 0) return Text(text);
    return Text.rich(
      TextSpan(
        children: [
          TextSpan(
            text: text.substring(0, at + 1),
            style: const TextStyle(fontWeight: FontWeight.w700),
          ),
          TextSpan(text: text.substring(at + 1)),
        ],
      ),
    );
  }
}
