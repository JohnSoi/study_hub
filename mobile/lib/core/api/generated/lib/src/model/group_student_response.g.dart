// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'group_student_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$GroupStudentResponse extends GroupStudentResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final String studentId;
  @override
  final GroupStudentStatus status;
  @override
  final DateTime joinedAt;
  @override
  final DateTime? leftAt;

  factory _$GroupStudentResponse(
          [void Function(GroupStudentResponseBuilder)? updates]) =>
      (GroupStudentResponseBuilder()..update(updates))._build();

  _$GroupStudentResponse._(
      {required this.id,
      required this.groupId,
      required this.studentId,
      required this.status,
      required this.joinedAt,
      this.leftAt})
      : super._();
  @override
  GroupStudentResponse rebuild(
          void Function(GroupStudentResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  GroupStudentResponseBuilder toBuilder() =>
      GroupStudentResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is GroupStudentResponse &&
        id == other.id &&
        groupId == other.groupId &&
        studentId == other.studentId &&
        status == other.status &&
        joinedAt == other.joinedAt &&
        leftAt == other.leftAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, joinedAt.hashCode);
    _$hash = $jc(_$hash, leftAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'GroupStudentResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('studentId', studentId)
          ..add('status', status)
          ..add('joinedAt', joinedAt)
          ..add('leftAt', leftAt))
        .toString();
  }
}

class GroupStudentResponseBuilder
    implements Builder<GroupStudentResponse, GroupStudentResponseBuilder> {
  _$GroupStudentResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  GroupStudentStatus? _status;
  GroupStudentStatus? get status => _$this._status;
  set status(GroupStudentStatus? status) => _$this._status = status;

  DateTime? _joinedAt;
  DateTime? get joinedAt => _$this._joinedAt;
  set joinedAt(DateTime? joinedAt) => _$this._joinedAt = joinedAt;

  DateTime? _leftAt;
  DateTime? get leftAt => _$this._leftAt;
  set leftAt(DateTime? leftAt) => _$this._leftAt = leftAt;

  GroupStudentResponseBuilder() {
    GroupStudentResponse._defaults(this);
  }

  GroupStudentResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _studentId = $v.studentId;
      _status = $v.status;
      _joinedAt = $v.joinedAt;
      _leftAt = $v.leftAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(GroupStudentResponse other) {
    _$v = other as _$GroupStudentResponse;
  }

  @override
  void update(void Function(GroupStudentResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  GroupStudentResponse build() => _build();

  _$GroupStudentResponse _build() {
    final _$result = _$v ??
        _$GroupStudentResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'GroupStudentResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'GroupStudentResponse', 'groupId'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'GroupStudentResponse', 'studentId'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'GroupStudentResponse', 'status'),
          joinedAt: BuiltValueNullFieldError.checkNotNull(
              joinedAt, r'GroupStudentResponse', 'joinedAt'),
          leftAt: leftAt,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
