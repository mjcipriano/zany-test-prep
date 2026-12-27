import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/credits_providers.dart';
import '../../core/app_info.dart';
import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/credit.dart';

/// What the app uses that others made, with the licence or the rights
/// statement of each: maps, texts, fonts, sounds and every picture shown as a
/// source. Written from the files that ship with them, not by hand.
class CreditsScreen extends ConsumerWidget {
  const CreditsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final groups = ref.watch(creditsProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Sources and credits')),
      body: groups.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (_, _) => const Center(
          child: Padding(
            padding: kPagePadding,
            child: Text('The list of credits could not be read.'),
          ),
        ),
        data: (groups) {
          final rows = <Widget>[
            for (final group in groups) ...[
              SectionLabel(group.title),
              for (final credit in group.credits) _CreditCard(credit: credit),
              Gap.s,
            ],
            const SectionLabel('Software'),
            AppCard(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
              child: ListTile(
                contentPadding: EdgeInsets.zero,
                title: const Text('Open-source packages'),
                subtitle: const Text('Flutter and the libraries in the app'),
                trailing: const Icon(Icons.chevron_right_rounded),
                onTap: () => showLicensePage(
                  context: context,
                  applicationName: 'Zany Test Prep',
                  applicationVersion: kAppVersion,
                ),
              ),
            ),
          ];
          return ListView.builder(
            padding: kPagePadding,
            itemCount: rows.length,
            itemBuilder: (context, i) => rows[i],
          );
        },
      ),
    );
  }
}

class _CreditCard extends StatelessWidget {
  const _CreditCard({required this.credit});

  final Credit credit;

  @override
  Widget build(BuildContext context) {
    final quiet = TextStyle(
      fontSize: 13,
      height: 1.4,
      color: Theme.of(context).colorScheme.onSurfaceVariant,
    );
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: AppCard(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 10),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              credit.name,
              style: const TextStyle(fontWeight: FontWeight.w700),
            ),
            if (credit.by.isNotEmpty) Text(credit.by),
            if (credit.use.isNotEmpty) ...[
              Gap.xs,
              Text(credit.use, style: quiet),
            ],
            if (credit.license.isNotEmpty) ...[
              Gap.xs,
              Text(credit.license, style: quiet),
            ],
            // Selectable, so that an address can be copied: the app is offline
            // and opens no pages itself.
            for (final url in {credit.licenseUrl, credit.url})
              if (url.isNotEmpty) SelectableText(url, style: quiet),
          ],
        ),
      ),
    );
  }
}
