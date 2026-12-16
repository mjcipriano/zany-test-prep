import 'package:flutter/material.dart';

import 'contrast.dart';
import 'ledge_border.dart';

/// Central design tokens and Material 3 themes (light + dark).
///
/// The look: a violet brand colour on a faintly tinted page, white cards and
/// buttons with a darker bottom "ledge" ([LedgeBorder]) so they read as
/// chunky tiles, and the rounded Fredoka face for anything that is a title,
/// a label or a number. Body copy (questions, passages, explanations) stays
/// in the platform's Roboto, which covers the maths symbols the content uses.
class AppTheme {
  static const seed = Color(0xFF5546E8); // zany violet
  static const correct = Color(0xFF22A35A);
  static const incorrect = Color(0xFFE5484D);
  static const streak = Color(0xFFFF8A1F);
  static const xpGold = Color(0xFFF5B62E);

  /// Bundled display face (assets/fonts, SIL OFL) for titles, buttons,
  /// labels and numbers.
  static const displayFont = 'Fredoka';

  /// Fixed-width face for program listings (bundled; covers ← ≤ ≥ ≠).
  static const codeFont = 'JetBrains Mono';

  /// Platform face for body copy.
  static const bodyFont = 'Roboto';

  /// Corner radii shared by cards, buttons and inputs.
  static const double cardRadius = 22;
  static const double controlRadius = 16;

  /// Accent colours for an exam's domains, by position in the exam's domain
  /// order (SAT: Reading & Writing, Math; ACT: English, Math, Reading, Science).
  static const domainPalette = [
    seed,
    Color(0xFF1E9E58), // green
    Color(0xFFB8255F), // raspberry
    Color(0xFF0B8F9C), // teal
    Color(0xFFE0701A), // orange
    Color(0xFF8E44AD), // grape
  ];

  static Color domainColor(int index) =>
      domainPalette[index < 0 ? 0 : index % domainPalette.length];

  static ThemeData light() => _build(Brightness.light);
  static ThemeData dark() => _build(Brightness.dark);

  static ColorScheme _scheme(Brightness brightness) {
    final base = ColorScheme.fromSeed(seedColor: seed, brightness: brightness);
    // Hand-picked surfaces and brand roles; every text/background pair below
    // is checked against WCAG AA in test/unit/contrast_test.dart.
    return brightness == Brightness.light
        ? base.copyWith(
            primary: seed,
            onPrimary: Colors.white,
            primaryContainer: const Color(0xFFE4E0FF),
            onPrimaryContainer: const Color(0xFF1D1266),
            secondary: const Color(0xFF007A72),
            onSecondary: Colors.white,
            secondaryContainer: const Color(0xFFCFF3EE),
            onSecondaryContainer: const Color(0xFF063B3A),
            tertiary: const Color(0xFFB8255F),
            onTertiary: Colors.white,
            tertiaryContainer: const Color(0xFFFFDDEA),
            onTertiaryContainer: const Color(0xFF5A0A2B),
            surface: const Color(0xFFF6F4FF),
            onSurface: const Color(0xFF1B1830),
            onSurfaceVariant: const Color(0xFF55506B),
            surfaceContainerLowest: Colors.white,
            surfaceContainerLow: const Color(0xFFFBFAFF),
            surfaceContainer: const Color(0xFFEEEAFB),
            // Cards: white on the tinted page.
            surfaceContainerHigh: Colors.white,
            surfaceContainerHighest: const Color(0xFFE5E0F5),
            outline: const Color(0xFF7A7591),
            outlineVariant: const Color(0xFFD9D4EA),
            surfaceTint: Colors.transparent,
          )
        : base.copyWith(
            primary: const Color(0xFFB4ABFF),
            onPrimary: const Color(0xFF1C1266),
            primaryContainer: const Color(0xFF3A2FA8),
            onPrimaryContainer: const Color(0xFFE6E2FF),
            secondary: const Color(0xFF6FDCD3),
            onSecondary: const Color(0xFF003734),
            secondaryContainer: const Color(0xFF0F4E4B),
            onSecondaryContainer: const Color(0xFFC9F5F0),
            tertiary: const Color(0xFFFF9CC0),
            onTertiary: const Color(0xFF5A0A2B),
            tertiaryContainer: const Color(0xFF6E1F42),
            onTertiaryContainer: const Color(0xFFFFE0EC),
            surface: const Color(0xFF12101C),
            onSurface: const Color(0xFFECE9F8),
            onSurfaceVariant: const Color(0xFFC5C0D9),
            surfaceContainerLowest: const Color(0xFF0D0B15),
            surfaceContainerLow: const Color(0xFF17141F),
            surfaceContainer: const Color(0xFF191626),
            surfaceContainerHigh: const Color(0xFF1F1C30),
            surfaceContainerHighest: const Color(0xFF2E2A45),
            outline: const Color(0xFF9A94B5),
            outlineVariant: const Color(0xFF3A3552),
            surfaceTint: Colors.transparent,
          );
  }

  static TextTheme _textTheme() {
    TextStyle display(FontWeight weight, {double? spacing}) => TextStyle(
      fontFamily: displayFont,
      fontWeight: weight,
      letterSpacing: spacing,
    );
    return TextTheme(
      displayLarge: display(FontWeight.w700),
      displayMedium: display(FontWeight.w700),
      displaySmall: display(FontWeight.w700),
      headlineLarge: display(FontWeight.w700),
      headlineMedium: display(FontWeight.w700),
      headlineSmall: display(FontWeight.w700),
      titleLarge: display(FontWeight.w600),
      titleMedium: display(FontWeight.w600, spacing: 0.1),
      titleSmall: display(FontWeight.w600, spacing: 0.1),
      labelLarge: display(FontWeight.w600, spacing: 0.2),
      labelMedium: display(FontWeight.w600, spacing: 0.3),
      labelSmall: display(FontWeight.w600, spacing: 0.3),
    );
  }

  static const _buttonText = TextStyle(
    fontFamily: displayFont,
    fontSize: 17,
    fontWeight: FontWeight.w600,
    letterSpacing: 0.2,
  );

  /// The ledge under a button: full height at rest, nearly flat while
  /// pressed, gone when disabled.
  static WidgetStateProperty<OutlinedBorder?> _ledgeShape({
    BorderSide side = BorderSide.none,
    Color ledgeColor = const Color(0x2E000000),
  }) => WidgetStateProperty.resolveWith((states) {
    final ledge = states.contains(WidgetState.disabled)
        ? 0.0
        : states.contains(WidgetState.pressed)
        ? 1.0
        : 4.0;
    return LedgeBorder(
      side: side,
      borderRadius: BorderRadius.circular(controlRadius),
      ledge: ledge,
      ledgeColor: ledgeColor,
    );
  });

  static ThemeData _build(Brightness brightness) {
    final scheme = _scheme(brightness);
    final outlineSide = BorderSide(color: scheme.outlineVariant, width: 2);
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      extensions: [AppColors.forScheme(scheme)],
      // Roboto is the Material/Android default; pinning it keeps body text
      // consistent everywhere. The emoji fallback family is a no-op on devices
      // (the OS supplies emoji) and lets the headless screenshot harness
      // render emoji.
      fontFamily: bodyFont,
      fontFamilyFallback: const ['NotoEmoji'],
      textTheme: _textTheme(),
      scaffoldBackgroundColor: scheme.surface,
      visualDensity: VisualDensity.adaptivePlatformDensity,
      appBarTheme: AppBarTheme(
        backgroundColor: scheme.surface,
        foregroundColor: scheme.onSurface,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        titleTextStyle: TextStyle(
          fontFamily: displayFont,
          fontSize: 22,
          fontWeight: FontWeight.w600,
          color: scheme.onSurface,
        ),
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        color: scheme.surfaceContainerHigh,
        shape: LedgeBorder(
          side: BorderSide(color: scheme.outlineVariant, width: 1.5),
          borderRadius: BorderRadius.circular(cardRadius),
          ledge: 3,
          ledgeColor: scheme.outlineVariant,
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: const Size.fromHeight(56),
          // The extra bottom padding keeps the label centred on the button's
          // face, above the ledge.
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 4),
          textStyle: _buttonText,
        ).copyWith(shape: _ledgeShape()),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style:
            OutlinedButton.styleFrom(
              minimumSize: const Size.fromHeight(56),
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 4),
              textStyle: _buttonText,
              backgroundColor: scheme.surfaceContainerHigh,
              side: outlineSide,
            ).copyWith(
              shape: _ledgeShape(
                side: outlineSide,
                ledgeColor: scheme.outlineVariant,
              ),
            ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(
          textStyle: _buttonText.copyWith(fontSize: 15),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(controlRadius),
          ),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: scheme.surfaceContainerHigh,
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(controlRadius),
          borderSide: outlineSide,
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(controlRadius),
          borderSide: outlineSide,
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(controlRadius),
          borderSide: BorderSide(color: scheme.primary, width: 2.5),
        ),
      ),
      chipTheme: ChipThemeData(
        side: BorderSide(color: scheme.outlineVariant, width: 1.5),
        shape: const StadiumBorder(),
        backgroundColor: scheme.surfaceContainerHigh,
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: scheme.surfaceContainerHigh,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(28)),
      ),
      bottomSheetTheme: BottomSheetThemeData(
        backgroundColor: scheme.surfaceContainerHigh,
        shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
        ),
      ),
      popupMenuTheme: PopupMenuThemeData(
        color: scheme.surfaceContainerHigh,
        shape: RoundedRectangleBorder(
          side: BorderSide(color: scheme.outlineVariant, width: 1.5),
          borderRadius: BorderRadius.circular(18),
        ),
      ),
      dividerTheme: DividerThemeData(color: scheme.outlineVariant),
      progressIndicatorTheme: ProgressIndicatorThemeData(
        color: scheme.primary,
        strokeCap: StrokeCap.round,
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
      ),
    );
  }
}

/// Spacing scale used throughout the app.
class Gap {
  static const xs = SizedBox(height: 4, width: 4);
  static const s = SizedBox(height: 8, width: 8);
  static const m = SizedBox(height: 16, width: 16);
  static const l = SizedBox(height: 24, width: 24);
  static const xl = SizedBox(height: 32, width: 32);
}

const kPagePadding = EdgeInsets.all(20);

/// Readable variants of the app's accent colours for the active theme, plus
/// the few brand surfaces Material's colour scheme has no role for.
///
/// The brand accents ([AppTheme.correct], [AppTheme.streak], rarity and
/// domain colours…) are bright mid-tones: fine as fills, too light for text
/// on the light theme's cards (an orange "12" on a pale orange pill is about
/// 2:1). Text and meaningful icons drawn in an accent go through [textOn],
/// which nudges the accent's lightness just enough to reach WCAG AA (4.5:1)
/// on a card and on the accent's own tint; fills behind white text use the
/// `*Fill` colours. In the dark theme most accents already pass and come back
/// unchanged.
@immutable
class AppColors extends ThemeExtension<AppColors> {
  const AppColors._({
    required this.card,
    required this.surface,
    required this.border,
    required this.hero,
    required this.onHero,
  });

  /// Derives the colours for [scheme] (cards are `surfaceContainerHigh`).
  factory AppColors.forScheme(ColorScheme scheme) {
    final light = scheme.brightness == Brightness.light;
    return AppColors._(
      card: scheme.surfaceContainerHigh,
      surface: scheme.surface,
      border: scheme.outlineVariant,
      hero: light ? scheme.primary : scheme.primaryContainer,
      onHero: light ? scheme.onPrimary : scheme.onPrimaryContainer,
    );
  }

  /// The two backgrounds accent text sits on: a card and the page itself.
  final Color card;
  final Color surface;

  /// Card and control outlines (also the ledge under plain cards).
  final Color border;

  /// The solid brand panel behind headline stats (Home, splash, summaries)
  /// and the text colour that reads on it.
  final Color hero;
  final Color onHero;

  static AppColors of(BuildContext context) =>
      Theme.of(context).extension<AppColors>() ??
      AppColors.forScheme(Theme.of(context).colorScheme);

  /// The strongest tint an accent is laid over (pills, chips, feedback bars).
  static const double tintAlpha = 0.18;

  /// A darker inset on the [hero] panel (stat pills, progress tracks).
  Color get heroInset => const Color(0x42000000);

  /// [accent] adjusted to read as text (4.5:1) on a card, on the page and on
  /// the accent's own [tintAlpha] tint over either.
  Color textOn(Color accent, {double minRatio = kContrastText}) {
    final tint = accent.withValues(alpha: tintAlpha);
    var c = accent;
    for (final bg in [
      card,
      surface,
      composite(tint, card),
      composite(tint, surface),
    ]) {
      c = readableOn(c, bg, minRatio: minRatio);
    }
    return c;
  }

  /// [accent] darkened just enough to carry white text (4.5:1).
  Color fillFor(Color accent) => readableOn(accent, const Color(0xFFFFFFFF));

  Color get correct => textOn(AppTheme.correct);
  Color get incorrect => textOn(AppTheme.incorrect);
  Color get streak => textOn(AppTheme.streak);
  Color get xp => textOn(AppTheme.xpGold);

  /// Backgrounds for white text (feedback buttons, count badges).
  Color get correctFill => fillFor(AppTheme.correct);
  Color get incorrectFill => fillFor(AppTheme.incorrect);

  @override
  AppColors copyWith() => this;

  @override
  AppColors lerp(AppColors? other, double t) =>
      other == null || t < 0.5 ? this : other;
}
