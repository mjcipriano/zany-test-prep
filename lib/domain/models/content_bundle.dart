import 'exam.dart';
import 'free_response.dart';
import 'lesson.dart';
import 'question.dart';
import 'skill.dart';

/// An exam's content, ready for the app to use offline.
///
/// It is shipped in two files (tools/exam_files.py). The first has all that
/// Home and the lessons need; the second is the practice bank, ten times
/// bigger for the SAT, which is loaded afterwards. Until [withBank] has added
/// it, [complete] is false and only the lessons' questions are here.
class ContentBundle {
  ContentBundle({
    required this.exam,
    required this.skillMap,
    required this.lessons,
    required List<Question> questions,
    this.freeResponse = const [],
    this.bankSize = 0,
  }) : _first = questions,
       _bank = null,
       _byId = {for (final q in questions) q.id: q},
       _lessonsById = {for (final l in lessons) l.id: l};

  ContentBundle._with(ContentBundle first, QuestionBank bank)
    : exam = first.exam,
      skillMap = first.skillMap,
      lessons = first.lessons,
      freeResponse = first.freeResponse,
      bankSize = first.bankSize,
      _first = first._first,
      _bank = bank,
      _byId = first._byId,
      _lessonsById = first._lessonsById;

  final Exam exam;
  final SkillMap skillMap;
  final List<Lesson> lessons;

  /// Free-response tasks with their scoring guides; empty for an exam
  /// without any (and for bundles built before they existed).
  final List<FreeResponseTask> freeResponse;

  /// How many questions are in the exam's second file.
  final int bankSize;

  final List<Question> _first;
  final QuestionBank? _bank;
  final Map<String, Question> _byId;
  final Map<String, Lesson> _lessonsById;

  /// Whether every question of the exam is here.
  bool get complete => bankSize == 0 || _bank != null;

  /// Every question of the exam: the lessons' and the practice bank's. Only
  /// for a [complete] bundle; screens get one from `AllQuestions`.
  late final List<Question> questions = () {
    assert(complete, 'the practice bank of ${exam.id} is not loaded');
    return [..._first, ...?_bank?.questions];
  }();

  /// This exam with its practice bank.
  ContentBundle withBank(QuestionBank bank) => ContentBundle._with(this, bank);

  /// The question, if it is here; one of the practice bank only is once that
  /// is loaded. See [mayHave].
  Question? question(String id) => _byId[id] ?? _bank?.byId[id];

  /// Whether the exam has this question, as far as can be told: every id
  /// begins with its exam's, so before the practice bank is loaded an id that
  /// is not a lesson's is taken to be in it.
  bool mayHave(String id) => question(id) != null || isInBank(id);

  /// Whether [id] can only be a question of the bank that is still to come.
  bool isInBank(String id) =>
      !complete && !_byId.containsKey(id) && id.startsWith('${exam.id}-');

  Lesson? lesson(String id) => _lessonsById[id];

  FreeResponseTask? freeResponseTask(String id) =>
      freeResponse.where((t) => t.id == id).firstOrNull;

  List<Question> questionsFor(Lesson lesson) => [
    for (final id in lesson.questionIds)
      if (_byId[id] != null) _byId[id]!,
  ];

  List<Lesson> lessonsForDomain(String domain) =>
      lessons.where((l) => l.domain == domain).toList()
        ..sort((a, b) => a.order.compareTo(b.order));

  String skillName(String skillId) => skillMap.nameFor(skillId);

  /// Domain ids in the exam's canonical order (skill map order, falling back
  /// to the exam descriptor's list).
  List<String> get domainIds => skillMap.domains.isNotEmpty
      ? skillMap.domains.map((d) => d.id).toList()
      : exam.domains;

  /// Position of [domain] in [domainIds]; unknown domains sort last.
  int domainIndex(String domain) {
    final i = domainIds.indexOf(domain);
    return i < 0 ? domainIds.length : i;
  }

  /// Human name for a domain id ("Reading & Writing", "Science", …).
  String domainName(String domain) {
    for (final d in skillMap.domains) {
      if (d.id == domain) return d.name;
    }
    return domain
        .split('_')
        .where((w) => w.isNotEmpty)
        .map((w) => w[0].toUpperCase() + w.substring(1))
        .join(' ');
  }

  factory ContentBundle.fromJson(Map<String, dynamic> json) {
    final lessons = (json['lessons'] as List)
        .map((e) => Lesson.fromJson(e as Map<String, dynamic>))
        .toList();
    final questions = (json['questions'] as List)
        .map((e) => Question.fromJson(e as Map<String, dynamic>))
        .toList();
    return ContentBundle(
      exam: Exam.fromJson(json['exam'] as Map<String, dynamic>),
      skillMap: SkillMap.fromJson(json['skills'] as Map<String, dynamic>),
      lessons: lessons,
      questions: questions,
      freeResponse: FreeResponseTask.listFromJson(json['free_response']),
      bankSize: json['bank'] as int? ?? 0,
    );
  }
}

/// An exam's second file: the questions beyond those of its lessons.
class QuestionBank {
  QuestionBank(this.questions) : byId = {for (final q in questions) q.id: q};

  factory QuestionBank.fromJson(Map<String, dynamic> json) => QuestionBank([
    for (final q in json['questions'] as List)
      Question.fromJson(q as Map<String, dynamic>),
  ]);

  final List<Question> questions;
  final Map<String, Question> byId;
}
