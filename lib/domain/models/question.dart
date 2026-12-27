import 'difficulty.dart';

/// The kind of question, which controls how it is rendered and answered.
enum QuestionType {
  multipleChoice,
  studentProduced,
  passageReading,
  grammarEditing,
  dataInterpretation,
  multiStepMath;

  static QuestionType parse(String value) {
    switch (value) {
      case 'multiple_choice':
        return QuestionType.multipleChoice;
      case 'student_produced':
        return QuestionType.studentProduced;
      case 'passage_reading':
        return QuestionType.passageReading;
      case 'grammar_editing':
        return QuestionType.grammarEditing;
      case 'data_interpretation':
        return QuestionType.dataInterpretation;
      case 'multi_step_math':
        return QuestionType.multiStepMath;
      default:
        return QuestionType.multipleChoice;
    }
  }

  bool get isStudentProduced => this == QuestionType.studentProduced;
}

/// A single answer choice for a multiple-choice-style question.
class Choice {
  const Choice({required this.id, required this.text, required this.rationale});

  final String id;
  final String text;
  final String rationale;

  factory Choice.fromJson(Map<String, dynamic> json) => Choice(
    id: json['id'] as String,
    text: json['text'] as String,
    rationale: json['rationale'] as String? ?? '',
  );
}

/// A picture used as a source: a cartoon, a poster, a photograph, an old map.
/// Where it comes from and its rights are in the ledger the credits screen
/// reads (`content/images/`).
class SourceImage {
  const SourceImage({required this.id, required this.alt, this.credit = ''});

  /// Names the file and the ledger entry.
  final String id;

  /// What is seen in the picture, words in it included.
  final String alt;

  /// The line under the picture: maker, title, place and date.
  final String credit;

  static const folder = 'assets/images/sources';

  String get asset => '$folder/$id.webp';

  factory SourceImage.fromJson(Map<String, dynamic> json) => SourceImage(
    id: json['id'] as String? ?? '',
    alt: json['alt'] as String? ?? '',
    credit: json['credit'] as String? ?? '',
  );
}

/// Optional supporting material shown above the question (passage or table).
class Stimulus {
  const Stimulus({
    required this.type,
    this.title,
    this.text,
    this.textB,
    this.table,
    this.figure,
    this.image,
    this.parts = const [],
  });

  /// 'passage', 'table', 'paired_passages', 'figure', 'image', 'code' or 'set'.
  final String type;
  final String? title;
  final String? text;
  final String? textB;
  final StimulusTable? table;

  /// Declarative diagram spec (kind + params) for `type == 'figure'`.
  final Map<String, dynamic>? figure;

  /// The picture of an `image` stimulus.
  final SourceImage? image;

  /// The pieces of a `type == 'set'` stimulus, shown one under another: an
  /// introduction, then tables or figures (an ACT Science passage), or the
  /// two or three sources of a history set. Each piece is itself a passage,
  /// table, figure or image stimulus.
  final List<Stimulus> parts;

  /// Several pieces under one title; see [parts].
  bool get isSet => type == 'set';

  bool get isPaired => type == 'paired_passages';
  bool get isTable => type == 'table';
  bool get isFigure => type == 'figure';
  bool get isImage => type == 'image';

  /// A program listing: shown in a fixed-width font with its line breaks and
  /// indentation kept (AP Computer Science Principles pseudocode).
  bool get isCode => type == 'code';

  /// Passages at least this long (both texts together) are ACT-length and get
  /// the phone reader layout (a scrollable, height-capped passage panel with
  /// numbered paragraphs). The short shared pool stays well under it.
  static const longPassageWords = 400;

  /// A student's draft at least this long, its sentences numbered, gets the
  /// same layout: eight questions in a row refer to its paragraphs, and two
  /// screens of text above each of them would hide the question.
  static const longDraftWords = 240;

  static final _sentenceNumber = RegExp(r'^\(\d+\) ');

  /// Every paragraph opens with a sentence number, as in AP English Language
  /// drafts. (ACT essays number sentences in at most some paragraphs.)
  bool get _isNumberedDraft =>
      type == 'passage' &&
      paragraphs.isNotEmpty &&
      paragraphs.every(_sentenceNumber.hasMatch);

  /// Words in [text] plus [textB].
  int get wordCount => _countWords(text) + _countWords(textB);

  /// An ACT-length prose passage (single or paired), or a long draft.
  bool get isLongPassage =>
      !isTable &&
      !isFigure &&
      (wordCount >= longPassageWords ||
          (wordCount >= longDraftWords && _isNumberedDraft));

  /// [text] split into paragraphs (blank-line separated).
  List<String> get paragraphs => _splitParagraphs(text);

  /// [textB] split into paragraphs (blank-line separated).
  List<String> get paragraphsB => _splitParagraphs(textB);

  static int _countWords(String? s) =>
      s == null || s.trim().isEmpty ? 0 : s.trim().split(RegExp(r'\s+')).length;

  static List<String> _splitParagraphs(String? s) => (s ?? '')
      .split(RegExp(r'\n\s*\n'))
      .map((p) => p.trim())
      .where((p) => p.isNotEmpty)
      .toList();

  factory Stimulus.fromJson(Map<String, dynamic> json) => Stimulus(
    type: json['type'] as String,
    title: json['title'] as String?,
    text: json['text'] as String?,
    textB: json['text_b'] as String?,
    table: json['table'] == null
        ? null
        : StimulusTable.fromJson(json['table'] as Map<String, dynamic>),
    figure: (json['figure'] as Map?)?.cast<String, dynamic>(),
    image: json['image'] is! Map
        ? null
        : SourceImage.fromJson((json['image'] as Map).cast<String, dynamic>()),
    parts: [
      for (final part in (json['parts'] as List?) ?? const [])
        Stimulus.fromJson((part as Map).cast<String, dynamic>()),
    ],
  );
}

class StimulusTable {
  const StimulusTable({
    this.caption,
    required this.headers,
    required this.rows,
  });

  final String? caption;
  final List<String> headers;
  final List<List<String>> rows;

  factory StimulusTable.fromJson(Map<String, dynamic> json) => StimulusTable(
    caption: json['caption'] as String?,
    headers: (json['headers'] as List).map((e) => e.toString()).toList(),
    rows: (json['rows'] as List)
        .map((r) => (r as List).map((e) => e.toString()).toList())
        .toList(),
  );
}

/// A wrong typed answer worth explaining: the value and what went wrong.
class CommonMistake {
  const CommonMistake({required this.value, required this.note});

  final num value;
  final String note;

  factory CommonMistake.fromJson(Map<String, dynamic> json) =>
      CommonMistake(value: json['value'] as num, note: json['note'] as String);
}

/// A numeric/string answer for student-produced (grid-in) questions.
class ProducedAnswer {
  const ProducedAnswer({
    required this.type,
    this.value,
    required this.accepted,
    this.tolerance = 0,
    this.mistakes = const [],
  });

  /// 'numeric' or 'string'.
  final String type;
  final num? value;
  final List<String> accepted;
  final double tolerance;

  /// Wrong answers students often type, each with a note.
  final List<CommonMistake> mistakes;

  bool get isNumeric => type == 'numeric';

  /// The answer as it is shown: "24", "−3/4", or "−8 or 3" when a question has
  /// several right answers. The first accepted form of each value is shown.
  String get display {
    if (!isNumeric) return accepted.firstOrNull ?? '';
    final shown = <double, String>{};
    for (final a in accepted) {
      final parts = a.split('/').map(double.tryParse).toList();
      final v = parts.contains(null)
          ? null
          : parts.length == 2
          ? parts[0]! / parts[1]!
          : parts[0]!;
      if (shown.keys.any((k) => v != null && (k - v).abs() < 1e-9)) continue;
      shown[v ?? double.nan] = a.replaceAll('-', '−');
    }
    return shown.values.join(' or ');
  }

  factory ProducedAnswer.fromJson(Map<String, dynamic> json) => ProducedAnswer(
    type: json['type'] as String,
    value: json['value'] as num?,
    accepted: (json['accepted'] as List).map((e) => e.toString()).toList(),
    tolerance: (json['tolerance'] as num?)?.toDouble() ?? 0,
    mistakes: [
      for (final m in (json['mistakes'] as List?) ?? const [])
        CommonMistake.fromJson((m as Map).cast<String, dynamic>()),
    ],
  );
}

/// An exam question. Exam-agnostic: SAT now, ACT/AP later.
class Question {
  const Question({
    required this.id,
    required this.examId,
    required this.domain,
    required this.section,
    required this.skill,
    this.subskill,
    required this.lessonId,
    required this.difficulty,
    required this.type,
    required this.estimatedTimeSeconds,
    required this.prompt,
    required this.explanation,
    required this.tags,
    this.stimulus,
    this.choices = const [],
    this.correctChoice,
    this.answer,
    this.answerVerification,
  });

  final String id;
  final String examId;
  final String domain;
  final String section;
  final String skill;
  final String? subskill;
  final String lessonId;
  final Difficulty difficulty;
  final QuestionType type;
  final int estimatedTimeSeconds;
  final String prompt;
  final String explanation;
  final List<String> tags;
  final Stimulus? stimulus;
  final List<Choice> choices;
  final String? correctChoice;
  final ProducedAnswer? answer;
  final String? answerVerification;

  factory Question.fromJson(Map<String, dynamic> json) => Question(
    id: json['question_id'] as String,
    examId: json['exam_id'] as String,
    domain: json['domain'] as String,
    section: json['section'] as String,
    skill: json['skill'] as String,
    subskill: json['subskill'] as String?,
    lessonId: json['lesson_id'] as String,
    difficulty: Difficulty.parse(json['difficulty'] as String?),
    type: QuestionType.parse(json['question_type'] as String),
    estimatedTimeSeconds: json['estimated_time_seconds'] as int,
    prompt: json['prompt'] as String,
    explanation: json['explanation'] as String,
    tags:
        (json['tags'] as List?)?.map((e) => e.toString()).toList() ?? const [],
    stimulus: json['stimulus'] == null
        ? null
        : Stimulus.fromJson(json['stimulus'] as Map<String, dynamic>),
    choices:
        (json['choices'] as List?)
            ?.map((e) => Choice.fromJson(e as Map<String, dynamic>))
            .toList() ??
        const [],
    correctChoice: json['correct_choice'] as String?,
    answer: json['answer'] == null
        ? null
        : ProducedAnswer.fromJson(json['answer'] as Map<String, dynamic>),
    answerVerification: json['answer_verification'] as String?,
  );

  /// Tag prefix that groups the questions of one long passage set.
  static const passageSetTagPrefix = 'passage-set:';

  /// The long passage set this question belongs to (its `passage-set:<id>`
  /// tag), or null. Questions of a set share one passage and are dealt together.
  String? get passageSetId {
    for (final t in tags) {
      if (t.startsWith(passageSetTagPrefix)) {
        return t.substring(passageSetTagPrefix.length);
      }
    }
    return null;
  }

  Choice? get correct {
    for (final c in choices) {
      if (c.id == correctChoice) return c;
    }
    return null;
  }
}
