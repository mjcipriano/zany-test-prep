import 'safe_json.dart';

/// One thing the app uses that others made: a picture, a dataset, a font.
class Credit {
  const Credit({
    required this.name,
    this.by = '',
    this.use = '',
    this.license = '',
    this.licenseUrl = '',
    this.url = '',
  });

  final String name;

  /// Who made it, and for a picture when.
  final String by;

  /// What the app uses it for, and what was changed.
  final String use;

  /// The licence's name; for a picture, what its holder says about rights.
  final String license;
  final String licenseUrl;

  /// Where it comes from.
  final String url;

  /// An entry of `content/credits.json`.
  factory Credit.fromJson(Map<String, dynamic> json) => Credit(
    name: asString(json['name']),
    by: asString(json['by']),
    use: asString(json['use']),
    license: asString(json['license']),
    licenseUrl: asString(json['license_url']),
    url: asString(json['url']),
  );

  /// An entry of a picture ledger, `content/images/<exam>.json`.
  factory Credit.fromPicture(Map<String, dynamic> json) {
    final url = asString(json['source_url']);
    final rightsUrl = asString(json['rights_url']);
    return Credit(
      name: asString(json['title']),
      by: [
        for (final key in ['creator', 'date'])
          if (asString(json[key]).isNotEmpty) asString(json[key]),
      ].join(', '),
      license: '“${asString(json['rights'])}”',
      licenseUrl: rightsUrl == url ? '' : rightsUrl,
      url: url,
    );
  }
}

/// Credits under one heading ("Maps", "Pictures: AP U.S. History").
class CreditGroup {
  const CreditGroup({required this.title, required this.credits});

  final String title;
  final List<Credit> credits;
}
