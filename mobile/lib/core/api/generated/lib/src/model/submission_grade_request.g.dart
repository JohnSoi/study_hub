// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'submission_grade_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SubmissionGradeRequest extends SubmissionGradeRequest {
  @override
  final int score;
  @override
  final String? feedback;

  factory _$SubmissionGradeRequest(
          [void Function(SubmissionGradeRequestBuilder)? updates]) =>
      (SubmissionGradeRequestBuilder()..update(updates))._build();

  _$SubmissionGradeRequest._({required this.score, this.feedback}) : super._();
  @override
  SubmissionGradeRequest rebuild(
          void Function(SubmissionGradeRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SubmissionGradeRequestBuilder toBuilder() =>
      SubmissionGradeRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SubmissionGradeRequest &&
        score == other.score &&
        feedback == other.feedback;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, score.hashCode);
    _$hash = $jc(_$hash, feedback.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SubmissionGradeRequest')
          ..add('score', score)
          ..add('feedback', feedback))
        .toString();
  }
}

class SubmissionGradeRequestBuilder
    implements Builder<SubmissionGradeRequest, SubmissionGradeRequestBuilder> {
  _$SubmissionGradeRequest? _$v;

  int? _score;
  int? get score => _$this._score;
  set score(int? score) => _$this._score = score;

  String? _feedback;
  String? get feedback => _$this._feedback;
  set feedback(String? feedback) => _$this._feedback = feedback;

  SubmissionGradeRequestBuilder() {
    SubmissionGradeRequest._defaults(this);
  }

  SubmissionGradeRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _score = $v.score;
      _feedback = $v.feedback;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SubmissionGradeRequest other) {
    _$v = other as _$SubmissionGradeRequest;
  }

  @override
  void update(void Function(SubmissionGradeRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SubmissionGradeRequest build() => _build();

  _$SubmissionGradeRequest _build() {
    final _$result = _$v ??
        _$SubmissionGradeRequest._(
          score: BuiltValueNullFieldError.checkNotNull(
              score, r'SubmissionGradeRequest', 'score'),
          feedback: feedback,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
