// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_attempt_start_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$QuizAttemptStartResponse extends QuizAttemptStartResponse {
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
  @override
  final BuiltList<QuizStudentQuestionResponse> questions;

  factory _$QuizAttemptStartResponse(
          [void Function(QuizAttemptStartResponseBuilder)? updates]) =>
      (QuizAttemptStartResponseBuilder()..update(updates))._build();

  _$QuizAttemptStartResponse._(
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
      this.passed,
      required this.questions})
      : super._();
  @override
  QuizAttemptStartResponse rebuild(
          void Function(QuizAttemptStartResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  QuizAttemptStartResponseBuilder toBuilder() =>
      QuizAttemptStartResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is QuizAttemptStartResponse &&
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
        passed == other.passed &&
        questions == other.questions;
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
    _$hash = $jc(_$hash, questions.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'QuizAttemptStartResponse')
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
          ..add('passed', passed)
          ..add('questions', questions))
        .toString();
  }
}

class QuizAttemptStartResponseBuilder
    implements
        Builder<QuizAttemptStartResponse, QuizAttemptStartResponseBuilder> {
  _$QuizAttemptStartResponse? _$v;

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

  ListBuilder<QuizStudentQuestionResponse>? _questions;
  ListBuilder<QuizStudentQuestionResponse> get questions =>
      _$this._questions ??= ListBuilder<QuizStudentQuestionResponse>();
  set questions(ListBuilder<QuizStudentQuestionResponse>? questions) =>
      _$this._questions = questions;

  QuizAttemptStartResponseBuilder() {
    QuizAttemptStartResponse._defaults(this);
  }

  QuizAttemptStartResponseBuilder get _$this {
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
      _questions = $v.questions.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(QuizAttemptStartResponse other) {
    _$v = other as _$QuizAttemptStartResponse;
  }

  @override
  void update(void Function(QuizAttemptStartResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  QuizAttemptStartResponse build() => _build();

  _$QuizAttemptStartResponse _build() {
    _$QuizAttemptStartResponse _$result;
    try {
      _$result = _$v ??
          _$QuizAttemptStartResponse._(
            id: BuiltValueNullFieldError.checkNotNull(
                id, r'QuizAttemptStartResponse', 'id'),
            quizId: BuiltValueNullFieldError.checkNotNull(
                quizId, r'QuizAttemptStartResponse', 'quizId'),
            studentId: BuiltValueNullFieldError.checkNotNull(
                studentId, r'QuizAttemptStartResponse', 'studentId'),
            attemptNumber: BuiltValueNullFieldError.checkNotNull(
                attemptNumber, r'QuizAttemptStartResponse', 'attemptNumber'),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'QuizAttemptStartResponse', 'status'),
            startedAt: BuiltValueNullFieldError.checkNotNull(
                startedAt, r'QuizAttemptStartResponse', 'startedAt'),
            expiresAt: BuiltValueNullFieldError.checkNotNull(
                expiresAt, r'QuizAttemptStartResponse', 'expiresAt'),
            completedAt: completedAt,
            answers: BuiltValueNullFieldError.checkNotNull(
                answers, r'QuizAttemptStartResponse', 'answers'),
            scorePercent: scorePercent,
            passed: passed,
            questions: questions.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'questions';
        questions.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'QuizAttemptStartResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
