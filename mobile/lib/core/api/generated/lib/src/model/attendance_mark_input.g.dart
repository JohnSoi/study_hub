// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attendance_mark_input.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$AttendanceMarkInput extends AttendanceMarkInput {
  @override
  final String studentId;
  @override
  final AttendanceStatus status;
  @override
  final String? comment;

  factory _$AttendanceMarkInput(
          [void Function(AttendanceMarkInputBuilder)? updates]) =>
      (AttendanceMarkInputBuilder()..update(updates))._build();

  _$AttendanceMarkInput._(
      {required this.studentId, required this.status, this.comment})
      : super._();
  @override
  AttendanceMarkInput rebuild(
          void Function(AttendanceMarkInputBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  AttendanceMarkInputBuilder toBuilder() =>
      AttendanceMarkInputBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is AttendanceMarkInput &&
        studentId == other.studentId &&
        status == other.status &&
        comment == other.comment;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, comment.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'AttendanceMarkInput')
          ..add('studentId', studentId)
          ..add('status', status)
          ..add('comment', comment))
        .toString();
  }
}

class AttendanceMarkInputBuilder
    implements Builder<AttendanceMarkInput, AttendanceMarkInputBuilder> {
  _$AttendanceMarkInput? _$v;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  AttendanceStatus? _status;
  AttendanceStatus? get status => _$this._status;
  set status(AttendanceStatus? status) => _$this._status = status;

  String? _comment;
  String? get comment => _$this._comment;
  set comment(String? comment) => _$this._comment = comment;

  AttendanceMarkInputBuilder() {
    AttendanceMarkInput._defaults(this);
  }

  AttendanceMarkInputBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _studentId = $v.studentId;
      _status = $v.status;
      _comment = $v.comment;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(AttendanceMarkInput other) {
    _$v = other as _$AttendanceMarkInput;
  }

  @override
  void update(void Function(AttendanceMarkInputBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  AttendanceMarkInput build() => _build();

  _$AttendanceMarkInput _build() {
    final _$result = _$v ??
        _$AttendanceMarkInput._(
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'AttendanceMarkInput', 'studentId'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'AttendanceMarkInput', 'status'),
          comment: comment,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
