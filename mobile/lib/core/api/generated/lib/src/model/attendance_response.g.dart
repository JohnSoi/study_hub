// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attendance_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AttendanceResponse extends AttendanceResponse {
  @override
  final String id;
  @override
  final String lessonId;
  @override
  final String studentId;
  @override
  final AttendanceStatus status;
  @override
  final String? comment;
  @override
  final String? markedBy;
  @override
  final DateTime markedAt;
  @override
  final bool charged;

  factory _$AttendanceResponse(
          [void Function(AttendanceResponseBuilder)? updates]) =>
      (AttendanceResponseBuilder()..update(updates))._build();

  _$AttendanceResponse._(
      {required this.id,
      required this.lessonId,
      required this.studentId,
      required this.status,
      this.comment,
      this.markedBy,
      required this.markedAt,
      required this.charged})
      : super._();
  @override
  AttendanceResponse rebuild(
          void Function(AttendanceResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AttendanceResponseBuilder toBuilder() =>
      AttendanceResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AttendanceResponse &&
        id == other.id &&
        lessonId == other.lessonId &&
        studentId == other.studentId &&
        status == other.status &&
        comment == other.comment &&
        markedBy == other.markedBy &&
        markedAt == other.markedAt &&
        charged == other.charged;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, lessonId.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, comment.hashCode);
    _$hash = $jc(_$hash, markedBy.hashCode);
    _$hash = $jc(_$hash, markedAt.hashCode);
    _$hash = $jc(_$hash, charged.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AttendanceResponse')
          ..add('id', id)
          ..add('lessonId', lessonId)
          ..add('studentId', studentId)
          ..add('status', status)
          ..add('comment', comment)
          ..add('markedBy', markedBy)
          ..add('markedAt', markedAt)
          ..add('charged', charged))
        .toString();
  }
}

class AttendanceResponseBuilder
    implements Builder<AttendanceResponse, AttendanceResponseBuilder> {
  _$AttendanceResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _lessonId;
  String? get lessonId => _$this._lessonId;
  set lessonId(String? lessonId) => _$this._lessonId = lessonId;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  AttendanceStatus? _status;
  AttendanceStatus? get status => _$this._status;
  set status(AttendanceStatus? status) => _$this._status = status;

  String? _comment;
  String? get comment => _$this._comment;
  set comment(String? comment) => _$this._comment = comment;

  String? _markedBy;
  String? get markedBy => _$this._markedBy;
  set markedBy(String? markedBy) => _$this._markedBy = markedBy;

  DateTime? _markedAt;
  DateTime? get markedAt => _$this._markedAt;
  set markedAt(DateTime? markedAt) => _$this._markedAt = markedAt;

  bool? _charged;
  bool? get charged => _$this._charged;
  set charged(bool? charged) => _$this._charged = charged;

  AttendanceResponseBuilder() {
    AttendanceResponse._defaults(this);
  }

  AttendanceResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _lessonId = $v.lessonId;
      _studentId = $v.studentId;
      _status = $v.status;
      _comment = $v.comment;
      _markedBy = $v.markedBy;
      _markedAt = $v.markedAt;
      _charged = $v.charged;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AttendanceResponse other) {
    _$v = other as _$AttendanceResponse;
  }

  @override
  void update(void Function(AttendanceResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AttendanceResponse build() => _build();

  _$AttendanceResponse _build() {
    final _$result = _$v ??
        _$AttendanceResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'AttendanceResponse', 'id'),
          lessonId: BuiltValueNullFieldError.checkNotNull(
              lessonId, r'AttendanceResponse', 'lessonId'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'AttendanceResponse', 'studentId'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'AttendanceResponse', 'status'),
          comment: comment,
          markedBy: markedBy,
          markedAt: BuiltValueNullFieldError.checkNotNull(
              markedAt, r'AttendanceResponse', 'markedAt'),
          charged: BuiltValueNullFieldError.checkNotNull(
              charged, r'AttendanceResponse', 'charged'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
