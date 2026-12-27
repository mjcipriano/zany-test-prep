import 'safe_json.dart';

/// What the exams give students on test day: which exam has which sheet
/// (`content/reference/index.json`).
class ReferenceIndex {
  const ReferenceIndex(this._entries);

  static const empty = ReferenceIndex({});

  final Map<String, ReferenceEntry> _entries;

  Iterable<String> get examIds => _entries.keys;

  ReferenceEntry? operator [](String examId) => _entries[examId];

  factory ReferenceIndex.fromJson(Map<String, dynamic> json) => ReferenceIndex({
    for (final e in asMap(json['exams']).entries)
      e.key: ReferenceEntry.fromJson(asMap(e.value)),
  });
}

/// One exam's line in the index.
class ReferenceEntry {
  const ReferenceEntry({
    required this.gives,
    this.sheetId,
    this.domains = const [],
    this.note = '',
    this.verified = false,
  });

  /// Whether the real exam hands out reference material.
  final bool gives;

  /// The app's copy of it, or null when the exam gives none (or the app has
  /// no copy yet).
  final String? sheetId;

  /// The parts of the exam that have the sheet; empty means all of them. The
  /// SAT shows its sheet in Math only.
  final List<String> domains;

  /// What to tell the student when there is no sheet to open.
  final String note;

  /// Whether this was read on the exam owner's own page.
  final bool verified;

  /// Whether a question of [domain] can have the sheet open beside it.
  bool covers(String? domain) =>
      sheetId != null &&
      (domain == null || domains.isEmpty || domains.contains(domain));

  factory ReferenceEntry.fromJson(Map<String, dynamic> json) => ReferenceEntry(
    gives: asBool(json['gives']),
    sheetId: asStringOrNull(json['sheet']),
    domains: asStringList(json['domains']),
    note: asString(json['note']),
    verified: asBool(json['verified']),
  );
}

/// A reference sheet: titled sections of formulas, tables and drawings.
class ReferenceSheet {
  const ReferenceSheet({
    required this.id,
    required this.title,
    required this.about,
    required this.sections,
  });

  final String id;
  final String title;

  /// Where the sheet comes from and how it differs from the real one.
  final String about;
  final List<ReferenceSection> sections;

  factory ReferenceSheet.fromJson(Map<String, dynamic> json) => ReferenceSheet(
    id: asString(json['id']),
    title: asString(json['title']),
    about: asString(json['about']),
    sections: [
      for (final s in asList(json['sections']))
        ReferenceSection.fromJson(asMap(s)),
    ],
  );
}

class ReferenceSection {
  const ReferenceSection({
    required this.id,
    required this.title,
    required this.items,
    this.intro = '',
    this.verified = false,
  });

  final String id;
  final String title;
  final String intro;
  final List<ReferenceItem> items;

  /// Whether every row was read against the exam owner's own page.
  final bool verified;

  factory ReferenceSection.fromJson(Map<String, dynamic> json) =>
      ReferenceSection(
        id: asString(json['id']),
        title: asString(json['title']),
        intro: asString(json['intro']),
        verified: asBool(json['verified']),
        items: [
          for (final i in asList(json['items']))
            ?ReferenceItem.fromJson(asMap(i)),
        ],
      );
}

/// One entry of a section. An unknown type is left out, so that an older app
/// still shows the rest of a newer sheet.
sealed class ReferenceItem {
  const ReferenceItem();

  static ReferenceItem? fromJson(Map<String, dynamic> json) =>
      switch (json['type']) {
        'formula' => FormulaItem.fromJson(json),
        'shape' => ShapeItem.fromJson(json),
        'fact' => FactItem(asString(json['text'])),
        'symbols' => SymbolsItem([
          for (final r in asList(json['rows'])) asStringList(r),
        ]),
        'table' => TableItem.fromJson(json),
        'grid' => GridItem.fromJson(json),
        'code' => CodeItem(
          label: asString(json['label']),
          code: asString(json['code']),
          text: asString(json['text']),
        ),
        'elements' => ElementsItem([
          for (final e in asList(json['elements']))
            ChemicalElement.fromJson(asMap(e)),
        ]),
        _ => null,
      };
}

/// One line of maths in the sheet markup (see `formula.dart`).
class FormulaLine {
  const FormulaLine({required this.math, this.name = '', this.say = ''});

  final String math;

  /// What this line gives ("mean", "volume"); empty when the label says it.
  final String name;

  /// Spoken instead of the wording worked out from [math].
  final String say;

  static List<FormulaLine> listFromJson(Object? json) => [
    for (final l in asList(json).map(asMap))
      FormulaLine(
        math: asString(l['math']),
        name: asString(l['name']),
        say: asString(l['say']),
      ),
  ];
}

class FormulaItem extends ReferenceItem {
  const FormulaItem({required this.label, required this.lines, this.note = ''});

  /// May hold markup ("One mean, \bar{x}").
  final String label;
  final List<FormulaLine> lines;
  final String note;

  factory FormulaItem.fromJson(Map<String, dynamic> json) => FormulaItem(
    label: asString(json['label']),
    lines: FormulaLine.listFromJson(json['lines']),
    note: asString(json['note']),
  );
}

/// A drawing of a figure with its formulas beside it.
class ShapeItem extends ReferenceItem {
  const ShapeItem({required this.shape, required this.formula});

  final String shape;
  final FormulaItem formula;

  factory ShapeItem.fromJson(Map<String, dynamic> json) => ShapeItem(
    shape: asString(json['shape']),
    formula: FormulaItem.fromJson(json),
  );
}

class FactItem extends ReferenceItem {
  const FactItem(this.text);
  final String text;
}

/// Letters and what they stand for: rows of `[symbol, meaning]`.
class SymbolsItem extends ReferenceItem {
  const SymbolsItem(this.rows);
  final List<List<String>> rows;
}

/// A small table that fits a phone. Cells may hold markup.
class TableItem extends ReferenceItem {
  const TableItem({
    required this.headers,
    required this.rows,
    this.caption = '',
    this.note = '',
    this.typed = false,
  });

  final String caption;
  final List<String> headers;

  /// The last column is what to type on a keyboard ("p-hat_1"): shown as it
  /// is, in the code face, and never read as markup.
  final bool typed;
  final List<List<String>> rows;
  final String note;

  factory TableItem.fromJson(Map<String, dynamic> json) => TableItem(
    caption: asString(json['caption']),
    headers: asStringList(json['headers']),
    rows: [for (final r in asList(json['rows'])) asStringList(r)],
    note: asString(json['note']),
    typed: asBool(json['typed']),
  );
}

/// A large table of numbers (z, t, chi-square). Its headings stay in view
/// while it scrolls both ways.
class GridItem extends ReferenceItem {
  const GridItem({
    required this.corner,
    required this.columns,
    required this.rows,
    this.secondTitle = '',
    this.secondColumns = const [],
  });

  /// The heading of the first column ("z", "df").
  final String corner;
  final List<String> columns;

  /// A second line of headings (confidence levels under the tail areas).
  final String secondTitle;
  final List<String> secondColumns;
  final List<GridRow> rows;

  factory GridItem.fromJson(Map<String, dynamic> json) {
    final second = asMap(json['second']);
    return GridItem(
      corner: asString(json['corner']),
      columns: asStringList(json['columns']),
      secondTitle: asString(second['title']),
      secondColumns: asStringList(second['columns']),
      rows: [
        for (final r in asList(json['rows']).map(asMap))
          GridRow(asString(r['h']), asStringList(r['v'])),
      ],
    );
  }
}

class GridRow {
  const GridRow(this.head, this.values);
  final String head;
  final List<String> values;
}

/// Program instructions, with what they do in words.
class CodeItem extends ReferenceItem {
  const CodeItem({required this.label, required this.code, required this.text});
  final String label;
  final String code;
  final String text;
}

/// The periodic table.
class ElementsItem extends ReferenceItem {
  const ElementsItem(this.elements);
  final List<ChemicalElement> elements;
}

class ChemicalElement {
  const ChemicalElement({
    required this.number,
    required this.symbol,
    required this.name,
    required this.period,
    this.group,
    this.mass,
  });

  final int number;
  final String symbol;
  final String name;
  final int period;

  /// Null for the two rows set apart under the table.
  final int? group;

  /// The standard atomic mass as printed, or null when the element has none.
  final String? mass;

  factory ChemicalElement.fromJson(Map<String, dynamic> json) =>
      ChemicalElement(
        number: asInt(json['z']),
        symbol: asString(json['symbol']),
        name: asString(json['name']),
        period: asInt(json['period']),
        group: json['group'] == null ? null : asInt(json['group']),
        mass: asStringOrNull(json['mass']),
      );
}
