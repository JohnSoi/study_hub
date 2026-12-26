// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'submission_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$SubmissionResponse extends SubmissionResponse {
  @override
  final String id;
  @override
  final String assignmentId;
  @override
  final String studentId;
  @override
  final String? textAnswer;
  @override
  final String? originalFilename;
  @override
  final String? mimeType;
  @override
  final int? sizeBytes;
  @override
  final SubmissionStatus status;
  @override
  final bool isLate;
  @override
  final int? score;
  @override
  final String? feedback;
  @override
  final String? gradedBy;
  @override
  final DateTime? gradedAt;
  @override
  final DateTime submittedAt;
  @override
  final DateTime updatedAt;

  factory _$SubmissionResponse(
          [void Function(SubmissionResponseBuilder)? updates]) =>
      (SubmissionResponseBuilder()..update(updates))._build();

  _$SubmissionResponse._(
      {required this.id,
      required this.assignmentId,
      required this.studentId,
      this.textAnswer,
      this.originalFilename,
      this.mimeType,
      this.sizeBytes,
      required this.status,
      required this.isLate,
      this.score,
      this.feedback,
      this.gradedBy,
      this.gradedAt,
      required this.submittedAt,
      required this.updatedAt})
      : super._();
  @override
  SubmissionResponse rebuild(
          void Function(SubmissionResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  SubmissionResponseBuilder toBuilder() =>
      SubmissionResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is SubmissionResponse &&
        id == other.id &&
        assignmentId == other.assignmentId &&
        studentId == other.studentId &&
        textAnswer == other.textAnswer &&
        originalFilename == other.originalFilename &&
        mimeType == other.mimeType &&
        sizeBytes == other.sizeBytes &&
        status == other.status &&
        isLate == other.isLate &&
        score == other.score &&
        feedback == other.feedback &&
        gradedBy == other.gradedBy &&
        gradedAt == other.gradedAt &&
        submittedAt == other.submittedAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, assignmentId.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, textAnswer.hashCode);
    _$hash = $jc(_$hash, originalFilename.hashCode);
    _$hash = $jc(_$hash, mimeType.hashCode);
    _$hash = $jc(_$hash, sizeBytes.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, isLate.hashCode);
    _$hash = $jc(_$hash, score.hashCode);
    _$hash = $jc(_$hash, feedback.hashCode);
    _$hash = $jc(_$hash, gradedBy.hashCode);
    _$hash = $jc(_$hash, gradedAt.hashCode);
    _$hash = $jc(_$hash, submittedAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'SubmissionResponse')
          ..add('id', id)
          ..add('assignmentId', assignmentId)
          ..add('studentId', studentId)
          ..add('textAnswer', textAnswer)
          ..add('originalFilename', originalFilename)
          ..add('mimeType', mimeType)
          ..add('sizeBytes', sizeBytes)
          ..add('status', status)
          ..add('isLate', isLate)
          ..add('score', score)
          ..add('feedback', feedback)
          ..add('gradedBy', gradedBy)
          ..add('gradedAt', gradedAt)
          ..add('submittedAt', submittedAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class SubmissionResponseBuilder
    implements Builder<SubmissionResponse, SubmissionResponseBuilder> {
  _$SubmissionResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _assignmentId;
  String? get assignmentId => _$this._assignmentId;
  set assignmentId(String? assignmentId) => _$this._assignmentId = assignmentId;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  String? _textAnswer;
  String? get textAnswer => _$this._textAnswer;
  set textAnswer(String? textAnswer) => _$this._textAnswer = textAnswer;

  String? _originalFilename;
  String? get originalFilename => _$this._originalFilename;
  set originalFilename(String? originalFilename) =>
      _$this._originalFilename = originalFilename;

  String? _mimeType;
  String? get mimeType => _$this._mimeType;
  set mimeType(String? mimeType) => _$this._mimeType = mimeType;

  int? _sizeBytes;
  int? get sizeBytes => _$this._sizeBytes;
  set sizeBytes(int? sizeBytes) => _$this._sizeBytes = sizeBytes;

  SubmissionStatus? _status;
  SubmissionStatus? get status => _$this._status;
  set status(SubmissionStatus? status) => _$this._status = status;

  bool? _isLate;
  bool? get isLate => _$this._isLate;
  set isLate(bool? isLate) => _$this._isLate = isLate;

  int? _score;
  int? get score => _$this._score;
  set score(int? score) => _$this._score = score;

  String? _feedback;
  String? get feedback => _$this._feedback;
  set feedback(String? feedback) => _$this._feedback = feedback;

  String? _gradedBy;
  String? get gradedBy => _$this._gradedBy;
  set gradedBy(String? gradedBy) => _$this._gradedBy = gradedBy;

  DateTime? _gradedAt;
  DateTime? get gradedAt => _$this._gradedAt;
  set gradedAt(DateTime? gradedAt) => _$this._gradedAt = gradedAt;

  DateTime? _submittedAt;
  DateTime? get submittedAt => _$this._submittedAt;
  set submittedAt(DateTime? submittedAt) => _$this._submittedAt = submittedAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  SubmissionResponseBuilder() {
    SubmissionResponse._defaults(this);
  }

  SubmissionResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _assignmentId = $v.assignmentId;
      _studentId = $v.studentId;
      _textAnswer = $v.textAnswer;
      _originalFilename = $v.originalFilename;
      _mimeType = $v.mimeType;
      _sizeBytes = $v.sizeBytes;
      _status = $v.status;
      _isLate = $v.isLate;
      _score = $v.score;
      _feedback = $v.feedback;
      _gradedBy = $v.gradedBy;
      _gradedAt = $v.gradedAt;
      _submittedAt = $v.submittedAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(SubmissionResponse other) {
    _$v = other as _$SubmissionResponse;
  }

  @override
  void update(void Function(SubmissionResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  SubmissionResponse build() => _build();

  _$SubmissionResponse _build() {
    final _$result = _$v ??
        _$SubmissionResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'SubmissionResponse', 'id'),
          assignmentId: BuiltValueNullFieldError.checkNotNull(
              assignmentId, r'SubmissionResponse', 'assignmentId'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'SubmissionResponse', 'studentId'),
          textAnswer: textAnswer,
          originalFilename: originalFilename,
          mimeType: mimeType,
          sizeBytes: sizeBytes,
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'SubmissionResponse', 'status'),
          isLate: BuiltValueNullFieldError.checkNotNull(
              isLate, r'SubmissionResponse', 'isLate'),
          score: score,
          feedback: feedback,
          gradedBy: gradedBy,
          gradedAt: gradedAt,
          submittedAt: BuiltValueNullFieldError.checkNotNull(
              submittedAt, r'SubmissionResponse', 'submittedAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'SubmissionResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
