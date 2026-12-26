// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'student_enrollment_item.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$StudentEnrollmentItem extends StudentEnrollmentItem {
  @override
  final String groupId;
  @override
  final String groupTitle;
  @override
  final String courseId;
  @override
  final GroupStudentStatus status;
  @override
  final DateTime joinedAt;
  @override
  final DateTime? leftAt;

  factory _$StudentEnrollmentItem(
          [void Function(StudentEnrollmentItemBuilder)? updates]) =>
      (StudentEnrollmentItemBuilder()..update(updates))._build();

  _$StudentEnrollmentItem._(
      {required this.groupId,
      required this.groupTitle,
      required this.courseId,
      required this.status,
      required this.joinedAt,
      this.leftAt})
      : super._();
  @override
  StudentEnrollmentItem rebuild(
          void Function(StudentEnrollmentItemBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  StudentEnrollmentItemBuilder toBuilder() =>
      StudentEnrollmentItemBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is StudentEnrollmentItem &&
        groupId == other.groupId &&
        groupTitle == other.groupTitle &&
        courseId == other.courseId &&
        status == other.status &&
        joinedAt == other.joinedAt &&
        leftAt == other.leftAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, groupTitle.hashCode);
    _$hash = $jc(_$hash, courseId.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, joinedAt.hashCode);
    _$hash = $jc(_$hash, leftAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'StudentEnrollmentItem')
          ..add('groupId', groupId)
          ..add('groupTitle', groupTitle)
          ..add('courseId', courseId)
          ..add('status', status)
          ..add('joinedAt', joinedAt)
          ..add('leftAt', leftAt))
        .toString();
  }
}

class StudentEnrollmentItemBuilder
    implements Builder<StudentEnrollmentItem, StudentEnrollmentItemBuilder> {
  _$StudentEnrollmentItem? _$v;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _groupTitle;
  String? get groupTitle => _$this._groupTitle;
  set groupTitle(String? groupTitle) => _$this._groupTitle = groupTitle;

  String? _courseId;
  String? get courseId => _$this._courseId;
  set courseId(String? courseId) => _$this._courseId = courseId;

  GroupStudentStatus? _status;
  GroupStudentStatus? get status => _$this._status;
  set status(GroupStudentStatus? status) => _$this._status = status;

  DateTime? _joinedAt;
  DateTime? get joinedAt => _$this._joinedAt;
  set joinedAt(DateTime? joinedAt) => _$this._joinedAt = joinedAt;

  DateTime? _leftAt;
  DateTime? get leftAt => _$this._leftAt;
  set leftAt(DateTime? leftAt) => _$this._leftAt = leftAt;

  StudentEnrollmentItemBuilder() {
    StudentEnrollmentItem._defaults(this);
  }

  StudentEnrollmentItemBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _groupId = $v.groupId;
      _groupTitle = $v.groupTitle;
      _courseId = $v.courseId;
      _status = $v.status;
      _joinedAt = $v.joinedAt;
      _leftAt = $v.leftAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(StudentEnrollmentItem other) {
    _$v = other as _$StudentEnrollmentItem;
  }

  @override
  void update(void Function(StudentEnrollmentItemBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  StudentEnrollmentItem build() => _build();

  _$StudentEnrollmentItem _build() {
    final _$result = _$v ??
        _$StudentEnrollmentItem._(
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'StudentEnrollmentItem', 'groupId'),
          groupTitle: BuiltValueNullFieldError.checkNotNull(
              groupTitle, r'StudentEnrollmentItem', 'groupTitle'),
          courseId: BuiltValueNullFieldError.checkNotNull(
              courseId, r'StudentEnrollmentItem', 'courseId'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'StudentEnrollmentItem', 'status'),
          joinedAt: BuiltValueNullFieldError.checkNotNull(
              joinedAt, r'StudentEnrollmentItem', 'joinedAt'),
          leftAt: leftAt,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
