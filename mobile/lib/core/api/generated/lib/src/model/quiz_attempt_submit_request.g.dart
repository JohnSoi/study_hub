// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_attempt_submit_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizAttemptSubmitRequest extends QuizAttemptSubmitRequest {
  @override
  final JsonObject? answers;

  factory _$QuizAttemptSubmitRequest(
          [void Function(QuizAttemptSubmitRequestBuilder)? updates]) =>
      (QuizAttemptSubmitRequestBuilder()..update(updates))._build();

  _$QuizAttemptSubmitRequest._({this.answers}) : super._();
  @override
  QuizAttemptSubmitRequest rebuild(
          void Function(QuizAttemptSubmitRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizAttemptSubmitRequestBuilder toBuilder() =>
      QuizAttemptSubmitRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizAttemptSubmitRequest && answers == other.answers;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, answers.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizAttemptSubmitRequest')
          ..add('answers', answers))
        .toString();
  }
}

class QuizAttemptSubmitRequestBuilder
    implements
        Builder<QuizAttemptSubmitRequest, QuizAttemptSubmitRequestBuilder> {
  _$QuizAttemptSubmitRequest? _$v;

  JsonObject? _answers;
  JsonObject? get answers => _$this._answers;
  set answers(JsonObject? answers) => _$this._answers = answers;

  QuizAttemptSubmitRequestBuilder() {
    QuizAttemptSubmitRequest._defaults(this);
  }

  QuizAttemptSubmitRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _answers = $v.answers;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizAttemptSubmitRequest other) {
    _$v = other as _$QuizAttemptSubmitRequest;
  }

  @override
  void update(void Function(QuizAttemptSubmitRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizAttemptSubmitRequest build() => _build();

  _$QuizAttemptSubmitRequest _build() {
    final _$result = _$v ??
        _$QuizAttemptSubmitRequest._(
          answers: answers,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
