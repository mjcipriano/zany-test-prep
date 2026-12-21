import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:zany_test_prep/features/lessons/question_view.dart';

void main() {
  test('a prompt names the marker it asks about', () {
    expect(askedMarker('the portion marked [7]?'), 7);
    expect(askedMarker('At the point marked [12], the writer'), 12);
    expect(askedMarker('Sentence 3 should be placed:'), isNull);
  });

  test('markers become bold spans and the asked one is tinted', () {
    const tint = Color(0xFF123456);
    final spans = markedSpans(
      'A [1: was] B. [2] C [3: then] D',
      focus: 3,
      tint: tint,
    );
    final texts = [for (final s in spans) (s as TextSpan).text];
    expect(texts, ['A ', '[1: was]', ' B. ', '[2]', ' C ', '[3: then]', ' D']);
    final styles = [for (final s in spans) (s as TextSpan).style];
    expect(styles[0], isNull);
    expect(styles[1]!.fontWeight, FontWeight.w700);
    expect(styles[1]!.backgroundColor, isNull);
    expect(styles[3]!.backgroundColor, isNull);
    expect(styles[5]!.backgroundColor, tint);
  });

  test('text without markers is one plain span', () {
    const tint = Color(0x00000000);
    final spans = markedSpans('No markers here.', tint: tint);
    expect(spans, hasLength(1));
    expect((spans.single as TextSpan).style, isNull);
  });
}
