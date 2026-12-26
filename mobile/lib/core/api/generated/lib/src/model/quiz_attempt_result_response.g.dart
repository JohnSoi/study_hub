// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_attempt_result_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizAttemptResultResponse extends QuizAttemptResultResponse {
  @override
  final String id;
  @override
  final String quizId;
  @override
  final String studentId;
  @override
  final int attemptNumber;
  @override
  final QuizAttemptStatus status;
  @override
  final DateTime startedAt;
  @override
  final DateTime expiresAt;
  @override
  final DateTime? completedAt;
  @override
  final JsonObject answers;
  @override
  final int? scorePercent;
  @override
  final bool? passed;

  factory _$QuizAttemptResultResponse(
          [void Function(QuizAttemptResultResponseBuilder)? updates]) =>
      (QuizAttemptResultResponseBuilder()..update(updates))._build();

  _$QuizAttemptResultResponse._(
      {required this.id,
      required this.quizId,
      required this.studentId,
      required this.attemptNumber,
      required this.status,
      required this.startedAt,
      required this.expiresAt,
      this.completedAt,
      required this.answers,
      this.scorePercent,
      this.passed})
      : super._();
  @override
  QuizAttemptResultResponse rebuild(
          void Function(QuizAttemptResultResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizAttemptResultResponseBuilder toBuilder() =>
      QuizAttemptResultResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizAttemptResultResponse &&
        id == other.id &&
        quizId == other.quizId &&
        studentId == other.studentId &&
        attemptNumber == other.attemptNumber &&
        status == other.status &&
        startedAt == other.startedAt &&
        expiresAt == other.expiresAt &&
        completedAt == other.completedAt &&
        answers == other.answers &&
        scorePercent == other.scorePercent &&
        passed == other.passed;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, quizId.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, attemptNumber.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, startedAt.hashCode);
    _$hash = $jc(_$hash, expiresAt.hashCode);
    _$hash = $jc(_$hash, completedAt.hashCode);
    _$hash = $jc(_$hash, answers.hashCode);
    _$hash = $jc(_$hash, scorePercent.hashCode);
    _$hash = $jc(_$hash, passed.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizAttemptResultResponse')
          ..add('id', id)
          ..add('quizId', quizId)
          ..add('studentId', studentId)
          ..add('attemptNumber', attemptNumber)
          ..add('status', status)
          ..add('startedAt', startedAt)
          ..add('expiresAt', expiresAt)
          ..add('completedAt', completedAt)
          ..add('answers', answers)
          ..add('scorePercent', scorePercent)
          ..add('passed', passed))
        .toString();
  }
}

class QuizAttemptResultResponseBuilder
    implements
        Builder<QuizAttemptResultResponse, QuizAttemptResultResponseBuilder> {
  _$QuizAttemptResultResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _quizId;
  String? get quizId => _$this._quizId;
  set quizId(String? quizId) => _$this._quizId = quizId;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  int? _attemptNumber;
  int? get attemptNumber => _$this._attemptNumber;
  set attemptNumber(int? attemptNumber) =>
      _$this._attemptNumber = attemptNumber;

  QuizAttemptStatus? _status;
  QuizAttemptStatus? get status => _$this._status;
  set status(QuizAttemptStatus? status) => _$this._status = status;

  DateTime? _startedAt;
  DateTime? get startedAt => _$this._startedAt;
  set startedAt(DateTime? startedAt) => _$this._startedAt = startedAt;

  DateTime? _expiresAt;
  DateTime? get expiresAt => _$this._expiresAt;
  set expiresAt(DateTime? expiresAt) => _$this._expiresAt = expiresAt;

  DateTime? _completedAt;
  DateTime? get completedAt => _$this._completedAt;
  set completedAt(DateTime? completedAt) => _$this._completedAt = completedAt;

  JsonObject? _answers;
  JsonObject? get answers => _$this._answers;
  set answers(JsonObject? answers) => _$this._answers = answers;

  int? _scorePercent;
  int? get scorePercent => _$this._scorePercent;
  set scorePercent(int? scorePercent) => _$this._scorePercent = scorePercent;

  bool? _passed;
  bool? get passed => _$this._passed;
  set passed(bool? passed) => _$this._passed = passed;

  QuizAttemptResultResponseBuilder() {
    QuizAttemptResultResponse._defaults(this);
  }

  QuizAttemptResultResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _quizId = $v.quizId;
      _studentId = $v.studentId;
      _attemptNumber = $v.attemptNumber;
      _status = $v.status;
      _startedAt = $v.startedAt;
      _expiresAt = $v.expiresAt;
      _completedAt = $v.completedAt;
      _answers = $v.answers;
      _scorePercent = $v.scorePercent;
      _passed = $v.passed;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizAttemptResultResponse other) {
    _$v = other as _$QuizAttemptResultResponse;
  }

  @override
  void update(void Function(QuizAttemptResultResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizAttemptResultResponse build() => _build();

  _$QuizAttemptResultResponse _build() {
    final _$result = _$v ??
        _$QuizAttemptResultResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'QuizAttemptResultResponse', 'id'),
          quizId: BuiltValueNullFieldError.checkNotNull(
              quizId, r'QuizAttemptResultResponse', 'quizId'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'QuizAttemptResultResponse', 'studentId'),
          attemptNumber: BuiltValueNullFieldError.checkNotNull(
              attemptNumber, r'QuizAttemptResultResponse', 'attemptNumber'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'QuizAttemptResultResponse', 'status'),
          startedAt: BuiltValueNullFieldError.checkNotNull(
              startedAt, r'QuizAttemptResultResponse', 'startedAt'),
          expiresAt: BuiltValueNullFieldError.checkNotNull(
              expiresAt, r'QuizAttemptResultResponse', 'expiresAt'),
          completedAt: completedAt,
          answers: BuiltValueNullFieldError.checkNotNull(
              answers, r'QuizAttemptResultResponse', 'answers'),
          scorePercent: scorePercent,
          passed: passed,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
