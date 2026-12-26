// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'group_teacher_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$GroupTeacherResponse extends GroupTeacherResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final String teacherId;
  @override
  final bool isPrimary;
  @override
  final DateTime assignedAt;
  @override
  final DateTime? unassignedAt;

  factory _$GroupTeacherResponse(
          [void Function(GroupTeacherResponseBuilder)? updates]) =>
      (GroupTeacherResponseBuilder()..update(updates))._build();

  _$GroupTeacherResponse._(
      {required this.id,
      required this.groupId,
      required this.teacherId,
      required this.isPrimary,
      required this.assignedAt,
      this.unassignedAt})
      : super._();
  @override
  GroupTeacherResponse rebuild(
          void Function(GroupTeacherResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  GroupTeacherResponseBuilder toBuilder() =>
      GroupTeacherResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is GroupTeacherResponse &&
        id == other.id &&
        groupId == other.groupId &&
        teacherId == other.teacherId &&
        isPrimary == other.isPrimary &&
        assignedAt == other.assignedAt &&
        unassignedAt == other.unassignedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, teacherId.hashCode);
    _$hash = $jc(_$hash, isPrimary.hashCode);
    _$hash = $jc(_$hash, assignedAt.hashCode);
    _$hash = $jc(_$hash, unassignedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'GroupTeacherResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('teacherId', teacherId)
          ..add('isPrimary', isPrimary)
          ..add('assignedAt', assignedAt)
          ..add('unassignedAt', unassignedAt))
        .toString();
  }
}

class GroupTeacherResponseBuilder
    implements Builder<GroupTeacherResponse, GroupTeacherResponseBuilder> {
  _$GroupTeacherResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _teacherId;
  String? get teacherId => _$this._teacherId;
  set teacherId(String? teacherId) => _$this._teacherId = teacherId;

  bool? _isPrimary;
  bool? get isPrimary => _$this._isPrimary;
  set isPrimary(bool? isPrimary) => _$this._isPrimary = isPrimary;

  DateTime? _assignedAt;
  DateTime? get assignedAt => _$this._assignedAt;
  set assignedAt(DateTime? assignedAt) => _$this._assignedAt = assignedAt;

  DateTime? _unassignedAt;
  DateTime? get unassignedAt => _$this._unassignedAt;
  set unassignedAt(DateTime? unassignedAt) =>
      _$this._unassignedAt = unassignedAt;

  GroupTeacherResponseBuilder() {
    GroupTeacherResponse._defaults(this);
  }

  GroupTeacherResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _teacherId = $v.teacherId;
      _isPrimary = $v.isPrimary;
      _assignedAt = $v.assignedAt;
      _unassignedAt = $v.unassignedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(GroupTeacherResponse other) {
    _$v = other as _$GroupTeacherResponse;
  }

  @override
  void update(void Function(GroupTeacherResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  GroupTeacherResponse build() => _build();

  _$GroupTeacherResponse _build() {
    final _$result = _$v ??
        _$GroupTeacherResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'GroupTeacherResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'GroupTeacherResponse', 'groupId'),
          teacherId: BuiltValueNullFieldError.checkNotNull(
              teacherId, r'GroupTeacherResponse', 'teacherId'),
          isPrimary: BuiltValueNullFieldError.checkNotNull(
              isPrimary, r'GroupTeacherResponse', 'isPrimary'),
          assignedAt: BuiltValueNullFieldError.checkNotNull(
              assignedAt, r'GroupTeacherResponse', 'assignedAt'),
          unassignedAt: unassignedAt,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
