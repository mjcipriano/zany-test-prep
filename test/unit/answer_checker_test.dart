import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/domain/models/difficulty.dart';
import 'package:zany_test_prep/domain/models/question.dart';
import 'package:zany_test_prep/domain/services/answer_checker.dart';

Question _mc() => const Question(
  id: 'q1',
  examId: 'sat',
  domain: 'math',
  section: 'algebra',
  skill: 'linear_equations',
  lessonId: 'l1',
  difficulty: Difficulty.easy,
  type: QuestionType.multipleChoice,
  estimatedTimeSeconds: 60,
  prompt: 'p',
  explanation: 'e',
  tags: ['t'],
  choices: [
    Choice(id: 'A', text: '1', rationale: 'r'),
    Choice(id: 'B', text: '2', rationale: 'r'),
  ],
  correctChoice: 'B',
);

Question _spr({
  num value = 12,
  List<String>? accepted,
  double tol = 0,
  List<CommonMistake> mistakes = const [],
}) => Question(
  id: 'q2',
  examId: 'sat',
  domain: 'math',
  section: 'algebra',
  skill: 'linear_equations',
  lessonId: 'l1',
  difficulty: Difficulty.medium,
  type: QuestionType.studentProduced,
  estimatedTimeSeconds: 75,
  prompt: 'p',
  explanation: 'e',
  tags: const ['t'],
  answer: ProducedAnswer(
    type: 'numeric',
    value: value,
    accepted: accepted ?? [value.toString()],
    tolerance: tol,
    mistakes: mistakes,
  ),
);

void main() {
  const checker = AnswerChecker();

  group('multiple choice', () {
    test('accepts the correct choice', () {
      expect(checker.checkChoice(_mc(), 'B'), isTrue);
    });
    test('rejects a wrong choice', () {
      expect(checker.checkChoice(_mc(), 'A'), isFalse);
    });
    test('rejects null', () {
      expect(checker.checkChoice(_mc(), null), isFalse);
    });
  });

  group('student produced numeric', () {
    test('exact integer match', () {
      expect(checker.checkProduced(_spr(value: 12), '12'), isTrue);
    });
    test('rejects wrong number', () {
      expect(checker.checkProduced(_spr(value: 12), '13'), isFalse);
    });
    test('whitespace tolerant', () {
      expect(checker.checkProduced(_spr(value: 12), '  12 '), isTrue);
    });
    test('within tolerance', () {
      expect(
        checker.checkProduced(_spr(value: 3.14, tol: 0.01), '3.15'),
        isTrue,
      );
      expect(
        checker.checkProduced(_spr(value: 3.14, tol: 0.01), '3.2'),
        isFalse,
      );
    });
    test('fraction equivalent to decimal', () {
      expect(
        checker.checkProduced(_spr(value: 0.5, accepted: const ['1/2']), '1/2'),
        isTrue,
      );
      expect(
        checker.checkProduced(_spr(value: 0.5, accepted: const ['0.5']), '1/2'),
        isTrue,
      );
    });
    test('a long decimal rounded or cut off to fill the field', () {
      final q = _spr(value: 5 / 18, accepted: ['5/18']);
      expect(checker.checkProduced(q, '5/18'), isTrue);
      expect(checker.checkProduced(q, '0.2778'), isTrue);
      expect(checker.checkProduced(q, '.2777'), isTrue);
      expect(checker.checkProduced(q, '0.277'), isTrue);
      expect(checker.checkProduced(q, '0.278'), isTrue);
      expect(checker.checkProduced(q, '0.28'), isFalse);
      expect(checker.checkProduced(q, '0.3'), isFalse);
      expect(checker.checkProduced(q, '0.279'), isFalse);
      final neg = _spr(value: -2 / 3, accepted: ['-2/3']);
      expect(checker.checkProduced(neg, '-0.666'), isTrue);
      expect(checker.checkProduced(neg, '−.6667'), isTrue);
      expect(checker.checkProduced(neg, '-0.67'), isFalse);
    });
    test('an exact decimal is not loosened', () {
      final q = _spr(value: 0.29, accepted: ['0.29']);
      expect(checker.checkProduced(q, '0.290'), isTrue);
      expect(checker.checkProduced(q, '0.289'), isFalse);
      expect(checker.checkProduced(q, '0.300'), isFalse);
      expect(checker.checkProduced(_spr(), '12.01'), isFalse);
    });
    test('empty input is wrong', () {
      expect(checker.checkProduced(_spr(value: 12), ''), isFalse);
    });
  });

  group('the entry rules of the digital SAT', () {
    final twoThirds = _spr(value: 2 / 3, accepted: ['2/3']);
    bool ok(Question q, String input) => checker.checkProduced(q, input);

    test('2/3 as the official directions list it', () {
      for (final s in ['2/3', '.6666', '.6667', '0.666', '0.667']) {
        expect(ok(twoThirds, s), isTrue, reason: s);
      }
      for (final s in ['0.66', '.66', '0.67', '.67', '.666', '.6665', '1/3']) {
        expect(ok(twoThirds, s), isFalse, reason: s);
      }
    });
    test('-1/3 as the official directions list it', () {
      final q = _spr(value: -1 / 3, accepted: ['-1/3']);
      for (final s in ['-1/3', '−1/3', '-.3333', '-0.333']) {
        expect(ok(q, s), isTrue, reason: s);
      }
      for (final s in ['-.33', '-0.33', '1/3', '.3333']) {
        expect(ok(q, s), isFalse, reason: s);
      }
    });
    test('7/2 as a fraction, a decimal, and an equal fraction', () {
      final q = _spr(value: 3.5, accepted: ['7/2', '3.5']);
      for (final s in ['7/2', '3.5', '3.50', '14/4', ' 7 / 2 ', '+3.5']) {
        expect(ok(q, s), isTrue, reason: s);
      }
      for (final s in ['3 1/2', '31/2', '3', '2/7', '7.2']) {
        expect(ok(q, s), isFalse, reason: s);
      }
    });
    test('a decimal without its zero, and a trailing point', () {
      final q = _spr(value: 0.75, accepted: ['3/4', '0.75']);
      expect(ok(q, '.75'), isTrue);
      expect(ok(_spr(value: -0.75, accepted: ['-3/4']), '-.75'), isTrue);
      expect(ok(_spr(), '12.'), isTrue);
    });
    test('a fraction too long for the field is typed as a decimal', () {
      final q = _spr(value: 1250 / 3, accepted: ['1250/3']);
      expect(ok(q, '416.6'), isTrue);
      expect(ok(q, '416.7'), isTrue);
      expect(ok(q, '417'), isFalse);
      expect(TypedEntry.read('1250/3').note, contains('Type 416.7'));
    });
    test('any one of several right answers', () {
      final q = _spr(value: 5, accepted: ['5', '-3/5', '-0.6']);
      for (final s in ['5', '-3/5', '-.6', '−0.6']) {
        expect(ok(q, s), isTrue, reason: s);
      }
      for (final s in ['3/5', '-5', '5, -3/5', '5 or -3/5']) {
        expect(ok(q, s), isFalse, reason: s);
      }
      expect(q.answer!.display, '5 or −3/5');
    });
    test('symbols are ignored, with a note', () {
      final q = _spr(value: 1250);
      for (final s in ['1,250', r'$1250', r'$1,250', r'$ 1250', '1250.00']) {
        expect(ok(q, s), isTrue, reason: s);
      }
      expect(ok(q, '12,50'), isFalse);
      expect(ok(q, '1.250'), isFalse);
      expect(TypedEntry.read('1,250').note, contains('type 1250'));
      expect(TypedEntry.read(r'$5').note, contains(r'$ sign'));
      expect(ok(_spr(value: -5), r'-$5'), isTrue);
    });
    test('a percent sign does not change the number', () {
      // The test has no percent sign, so 50% is the number 50.
      expect(ok(_spr(value: 50), '50%'), isTrue);
      expect(ok(_spr(value: 0.5, accepted: ['1/2']), '50%'), isFalse);
      expect(TypedEntry.read('50%').note, contains('% sign'));
    });
    test('what the field cannot hold is not graded, and says why', () {
      for (final (input, says) in [
        ('3 1/2', 'gets no credit there. Type 7/2 or 3.5.'),
        ('-2 1/4', 'Type −9/4 or −2.25.'),
        ('1 2/3', 'gets no credit there. Type 5/3.'),
        ('12 cm', 'without units'),
        ('x = 12', 'number only'),
        ('5, 6', 'one answer only'),
        ('3 4', 'without spaces'),
        ('4/0', 'over 0'),
      ]) {
        expect(checker.canCheck(_spr(), input), isFalse, reason: input);
        expect(ok(_spr(), input), isFalse, reason: input);
        final note = TypedEntry.read(input).note!;
        final said = says == 'without units' ? 'Leave out units' : says;
        expect(note, contains(said), reason: input);
      }
      expect(ok(_spr(value: 15.5), '3 1/2'), isFalse);
      for (final s in ['', '-', '.', '3/', '-3/']) {
        expect(checker.canCheck(_spr(), s), isFalse);
        expect(TypedEntry.read(s).note, isNull, reason: 'still typing: "$s"');
      }
      expect(checker.canCheck(_spr(), '13'), isTrue);
    });
    test('an entry longer than the field is graded, with a note', () {
      expect(ok(twoThirds, '0.66667'), isTrue);
      expect(
        TypedEntry.read('0.66667').note,
        'The field on the test holds 5 characters, or 6 with a minus sign. '
        'Type .6667 or 0.667.',
      );
      expect(TypedEntry.read('-0.333').note, isNull);
      expect(TypedEntry.read('0.667').note, isNull);
      expect(TypedEntry.read('-12345').note, isNull);
      expect(TypedEntry.read('123456').note, contains('5 characters'));
    });
    test('letters that Dart would read as numbers are not', () {
      for (final s in ['1e3', 'Infinity', 'NaN', '0x10']) {
        expect(AnswerChecker.parseNumeric(s), isNull, reason: s);
      }
    });
  });

  group('what went wrong', () {
    final q = _spr(
      value: 27 / 2,
      accepted: ['27/2', '13.5'],
      mistakes: const [
        CommonMistake(value: 27, note: 'You forgot the factor of ½.'),
        CommonMistake(value: 2 / 3, note: 'Upside down.'),
      ],
    );
    test('a common mistake gets its note', () {
      expect(checker.explainMiss(q, '27'), 'You forgot the factor of ½.');
      expect(checker.explainMiss(q, '54/2'), 'You forgot the factor of ½.');
      expect(checker.explainMiss(q, '.6667'), 'Upside down.');
    });
    test('other wrong answers and right ones get none', () {
      expect(checker.explainMiss(q, '26'), isNull);
      expect(checker.explainMiss(q, '13.5'), isNull);
      expect(checker.explainMiss(q, 'abc'), isNull);
      expect(checker.explainMiss(_mc(), '1'), isNull);
    });
    test('a decimal rounded too early', () {
      final third = _spr(value: 2 / 3, accepted: ['2/3']);
      const note =
          'This is rounded too early. Fill the field: type .6667 or 0.667.';
      expect(checker.explainMiss(third, '0.67'), note);
      expect(checker.explainMiss(third, '.66'), note);
      expect(checker.explainMiss(third, '0.6'), note);
      expect(checker.explainMiss(third, '0.5'), isNull);
    });
    test('reads mistakes from the content', () {
      final a = ProducedAnswer.fromJson(const {
        'type': 'numeric',
        'value': 3,
        'accepted': ['3'],
        'mistakes': [
          {'value': 6, 'note': 'Twice the answer.'},
        ],
      });
      expect(a.mistakes.single.value, 6);
      expect(a.mistakes.single.note, 'Twice the answer.');
      expect(a.display, '3');
    });
  });

  group('parseNumeric', () {
    test('parses fractions and decimals', () {
      expect(AnswerChecker.parseNumeric('3/4'), closeTo(0.75, 1e-9));
      expect(AnswerChecker.parseNumeric('-2.5'), closeTo(-2.5, 1e-9));
      expect(AnswerChecker.parseNumeric('50%'), closeTo(50, 1e-9));
      expect(AnswerChecker.parseNumeric('abc'), isNull);
      expect(AnswerChecker.parseNumeric('1/0'), isNull);
    });
  });
}
