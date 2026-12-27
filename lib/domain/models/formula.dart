/// The maths markup of the reference sheets: a few TeX-like commands over
/// plain text. `tools/content_gen/reference_sheets.py` lists them.
library;

sealed class MathNode {
  const MathNode();
}

/// Characters printed as they are.
class MathText extends MathNode {
  const MathText(this.text);
  final String text;
}

class MathRow extends MathNode {
  const MathRow(this.children);
  final List<MathNode> children;
}

/// [base] with something small below or above to its right.
class MathScript extends MathNode {
  const MathScript(this.base, {this.sub, this.sup});
  final MathNode base;
  final MathNode? sub;
  final MathNode? sup;
}

class MathFraction extends MathNode {
  const MathFraction(this.top, this.bottom);
  final MathNode top;
  final MathNode bottom;
}

class MathRoot extends MathNode {
  const MathRoot(this.body);
  final MathNode body;
}

/// Parentheses as tall as what they hold.
class MathParen extends MathNode {
  const MathParen(this.body);
  final MathNode body;
}

/// n over x in parentheses: the number of ways to choose x of n.
class MathChoose extends MathNode {
  const MathChoose(this.top, this.bottom);
  final MathNode top;
  final MathNode bottom;
}

enum MathAccentKind { bar, hat, vec }

/// A mark over a letter: x-bar, p-hat, a vector.
class MathAccent extends MathNode {
  const MathAccent(this.kind, this.body);
  final MathAccentKind kind;
  final MathNode body;
}

/// "Is proportional to", drawn because the app's fonts have no such sign.
class MathProportional extends MathNode {
  const MathProportional();
}

/// Whether [text] needs [parseMath] at all.
bool hasMathMarkup(String text) => text.contains(RegExp(r'[\\^_]'));

/// Parses the markup. Throws [FormatException] on an unknown command or an
/// unclosed brace; the sheets are checked by tests, so the app never sees one.
MathNode parseMath(String source) => _Parser(source).parse();

class _Parser {
  _Parser(this.s);

  final String s;
  int i = 0;

  MathNode parse() {
    final row = _row(until: null);
    if (i < s.length) throw FormatException('Unexpected }', s, i);
    return row;
  }

  MathNode _row({required String? until}) {
    final out = <MathNode>[];
    final plain = StringBuffer();
    void flush() {
      if (plain.isEmpty) return;
      out.add(MathText(plain.toString()));
      plain.clear();
    }

    while (i < s.length && s[i] != '}') {
      final MathNode atom;
      if (s[i] == r'\') {
        flush();
        atom = _command();
      } else {
        // Characters outside the basic plane do not occur in the sheets.
        atom = MathText(s[i++]);
      }
      final scripted = _scripts(atom);
      if (scripted is MathText) {
        plain.write(scripted.text);
      } else {
        flush();
        out.add(scripted);
      }
    }
    if (until != null) {
      if (i >= s.length) throw FormatException('Missing }', s, i);
      i++;
    }
    flush();
    return out.length == 1 ? out.single : MathRow(out);
  }

  MathNode _scripts(MathNode base) {
    MathNode? sub, sup;
    while (i < s.length && (s[i] == '_' || s[i] == '^')) {
      final up = s[i++] == '^';
      final script = _argument();
      if (up) {
        sup = script;
      } else {
        sub = script;
      }
    }
    if (sub == null && sup == null) return base;
    return MathScript(base, sub: sub, sup: sup);
  }

  /// One character, one command, or a braced row.
  MathNode _argument() {
    if (i >= s.length) throw FormatException('Missing argument', s, i);
    if (s[i] == '{') {
      i++;
      return _row(until: '}');
    }
    if (s[i] == r'\') return _command();
    return MathText(s[i++]);
  }

  MathNode _command() {
    final m = RegExp(r'\\[a-z]+').matchAsPrefix(s, i);
    if (m == null) throw FormatException('Missing command name', s, i);
    i = m.end;
    switch (m.group(0)) {
      case r'\frac':
        final top = _argument();
        return MathFraction(top, _argument());
      case r'\choose':
        final top = _argument();
        return MathChoose(top, _argument());
      case r'\sqrt':
        return MathRoot(_argument());
      case r'\paren':
        return MathParen(_argument());
      case r'\bar':
        return MathAccent(MathAccentKind.bar, _argument());
      case r'\hat':
        return MathAccent(MathAccentKind.hat, _argument());
      case r'\vec':
        return MathAccent(MathAccentKind.vec, _argument());
      case r'\propto':
        return const MathProportional();
    }
    throw FormatException('Unknown command ${m.group(0)}', s, m.start);
  }
}

/// [source] in words, for a screen reader: `\frac{s}{\sqrt{n}}` is
/// "s over the square root of n". With [prose], runs of letters are words of
/// a sentence ("One mean") rather than letters multiplied together ("mv").
String speakMath(String source, {bool prose = false}) {
  if (prose && !source.contains(RegExp(r'[\\^_/−→←∪∩Σ≤≥±°Ψ]'))) return source;
  return _tidy(_Speaker(prose: prose).say(parseMath(source)));
}

String _tidy(String words) => words
    .replaceAll(RegExp(r'\s+'), ' ')
    .replaceAll(' ,', ',')
    .replaceAll(RegExp(',+'), ',')
    .replaceAll(RegExp(r'^[ ,]+|[ ,]+$'), '');

class _Speaker {
  _Speaker({required this.prose});

  final bool prose;

  /// Open parentheses so far: true for a group that was spoken as a bracket,
  /// false for the parentheses of a function.
  final List<bool> _depth = [];

  static const _signs = {
    '=': ' equals ',
    '+': ' plus ',
    '−': ' minus ',
    '×': ' times ',
    '·': ' times ',
    '±': ' plus or minus ',
    '≤': ' is at most ',
    '≥': ' is at least ',
    '≠': ' is not equal to ',
    '|': ' given ',
    '∪': ' or ',
    '∩': ' and ',
    '∥': ' parallel ',
    '⊥': ' perpendicular ',
    '′': ' prime ',
    '∞': ' infinity ',
    '[': ' concentration of ',
    ']': ' ',
    'Σ': ' the sum of ',
    'Δ': ' delta ',
    'Ψ': ' psi ',
    'α': ' alpha ',
    'ε': ' epsilon ',
    'θ': ' theta ',
    'λ': ' lambda ',
    'μ': ' mu ',
    'ν': ' nu ',
    'π': ' pi ',
    'ρ': ' rho ',
    'σ': ' sigma ',
    'τ': ' tau ',
    'χ': ' chi ',
    'ω': ' omega ',
    'ℓ': ' l ',
  };

  static const _halves = {
    '1/2': 'one half ',
    '1/3': 'one third ',
    '4/3': 'four thirds ',
  };

  static const _words = {
    'sin', 'cos', 'tan', 'log', 'ln', 'pH', 'pOH', 'of', 'or', 'and', //
    'the', 'is',
  };

  /// Letters that stand for quantities are read one by one ("m v").
  String _letters(String run) {
    if (prose || run.length < 2 || _words.contains(run)) return run;
    if (run.length > 3 && run == run.toLowerCase()) return run;
    return run.split('').join(' ');
  }

  String _text(String text) {
    final out = StringBuffer();
    var i = 0;
    while (i < text.length) {
      final letters = RegExp('[A-Za-z]+').matchAsPrefix(text, i);
      if (letters != null) {
        out.write(' ${_letters(letters.group(0)!)} ');
        i = letters.end;
        continue;
      }
      final c = text[i];
      final before = i == 0 ? '' : text[i - 1];
      if (text.startsWith('...', i)) {
        out.write(' and so on ');
        i += 3;
        continue;
      }
      if (prose && c == '/') {
        out.write(' per ');
      } else if (prose && '()|[]'.contains(c)) {
        out.write(c);
      } else if (c == '/') {
        out.write(' over ');
      } else if (c == '°') {
        out.write(
          RegExp('[0-9]').hasMatch(before) ? ' degrees ' : ' standard ',
        );
      } else if (c == '(') {
        // P(A) and E(X) are functions; other parentheses hold a group.
        final group = before != 'P' && before != 'E';
        out.write(group ? ', open bracket ' : ' of ');
        _depth.add(group);
      } else if (c == ')') {
        final group = _depth.isEmpty || _depth.removeLast();
        out.write(group ? ' close bracket, ' : ', ');
      } else {
        out.write(_signs[c] ?? c);
      }
      i++;
    }
    return out.toString();
  }

  String say(MathNode node) {
    switch (node) {
      case MathText(:final text):
        return _text(text);
      case MathRow(:final children):
        return children.map(say).join(' ');
      case MathScript(:final base, :final sub, :final sup):
        final out = StringBuffer(say(base));
        if (sub != null) out.write(' sub ${_sub(sub)} ');
        if (sup != null) out.write(_power(say(sup).trim()));
        return out.toString();
      case MathFraction(:final top, :final bottom):
        final a = _tidy(say(top)), b = _tidy(say(bottom));
        final known = _halves['$a/$b'];
        if (known != null) return known;
        return _simple(top) && _simple(bottom)
            ? ' $a over $b, '
            : ', the fraction $a, over $b, end fraction, ';
      case MathRoot(:final body):
        final inside = _tidy(say(body));
        return _simple(body)
            ? ' the square root of $inside, '
            : ' the square root of $inside, end root, ';
      case MathParen(:final body):
        return ', open bracket ${_tidy(say(body))}, close bracket, ';
      case MathChoose(:final top, :final bottom):
        return ' ${say(top)} choose ${say(bottom)}, ';
      case MathAccent(:final kind, :final body):
        return switch (kind) {
          MathAccentKind.bar => ' ${say(body)} bar ',
          MathAccentKind.hat => ' ${say(body)} hat ',
          MathAccentKind.vec => ' vector ${say(body)} ',
        };
      case MathProportional():
        return ' is proportional to ';
    }
  }

  static const _subscripts = {
    'avg': 'average',
    'cm': 'center of mass',
    'inst': 'instantaneous',
    'max': 'maximum',
    'sys': 'system',
  };

  /// A subscript of several letters is a word ("net"), not a product.
  String _sub(MathNode node) {
    if (node is MathText && RegExp(r'^[a-z]{2,}$').hasMatch(node.text)) {
      return _subscripts[node.text] ?? node.text;
    }
    return say(node);
  }

  static String _power(String sup) => switch (sup) {
    '2' => ' squared ',
    '3' => ' cubed ',
    'plus' || 'minus' => ' $sup ',
    _ => ' to the power $sup, ',
  };

  /// Short enough to follow without saying where it ends.
  static bool _simple(MathNode node) => switch (node) {
    MathText(:final text) => !text.contains(RegExp('[-+−×(]')),
    MathScript(:final base) => _simple(base),
    MathAccent() => true,
    MathRow(:final children) => children.every(_simple),
    MathRoot(:final body) => _simple(body),
    _ => false,
  };
}
