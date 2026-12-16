import 'dart:io';

import 'package:flutter/services.dart';

// Real fonts for tests that measure or render text. By default flutter_test
// draws every glyph as a full-em box, which is useless for screenshots and
// makes layout checks at large text sizes wildly pessimistic.

/// The Flutter SDK's bundled Material fonts (Roboto, Material Icons): from
/// FLUTTER_ROOT, the running tester binary's SDK, or the repo's .tooling/
/// checkout. Null when none of those has them.
final String? materialFontDir = () {
  const rel = 'bin/cache/artifacts/material_fonts';
  final exe = Platform.resolvedExecutable;
  final cache = exe.indexOf('/bin/cache/');
  final root = Platform.environment['FLUTTER_ROOT'];
  for (final dir in [
    if (root != null) '$root/$rel',
    if (cache > 0) '${exe.substring(0, cache)}/$rel',
    '.tooling/flutter/$rel',
  ]) {
    if (File('$dir/Roboto-Regular.ttf').existsSync()) return dir;
  }
  return null;
}();

/// Whether the real Roboto/Material Icons fonts ship with this Flutter SDK
/// (they do with every standard install; tests that need them skip
/// otherwise).
bool get kRealFontsAvailable => materialFontDir != null;

Future<void> _load(String family, Iterable<String> paths) async {
  final loader = FontLoader(family);
  var added = 0;
  for (final path in paths) {
    final file = File(path);
    if (!file.existsSync()) continue;
    loader.addFont(Future.value(ByteData.sublistView(file.readAsBytesSync())));
    added++;
  }
  if (added > 0) await loader.load();
}

/// Loads the fonts the app draws with, so text measures and renders like on
/// a phone: Roboto and Material Icons from the SDK and the bundled Fredoka
/// display face and the JetBrains Mono code face from assets/fonts. With [emoji], also an emoji font (when
/// one is installed) for the theme's `NotoEmoji` fallback family, so
/// screenshots show emoji instead of empty boxes. The SDK fonts are skipped
/// when [kRealFontsAvailable] is false.
Future<void> loadRealFonts({bool emoji = false}) async {
  final sdk = materialFontDir;
  if (sdk != null) {
    await _load('Roboto', [
      for (final weight in ['Regular', 'Medium', 'Bold', 'Black'])
        '$sdk/Roboto-$weight.ttf',
    ]);
    await _load('MaterialIcons', ['$sdk/MaterialIcons-Regular.otf']);
  }
  await _load('Fredoka', [
    for (final weight in ['Medium', 'SemiBold', 'Bold'])
      'assets/fonts/Fredoka-$weight.ttf',
  ]);
  await _load('JetBrains Mono', ['assets/fonts/JetBrainsMono-Regular.ttf']);
  if (!emoji) return;
  await _load('NotoEmoji', [
    '.tooling/fonts/NotoEmoji-Regular.ttf',
    '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',
  ]);
}
