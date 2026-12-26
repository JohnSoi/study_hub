// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'makeup_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$MakeupResponse extends MakeupResponse {
  @override
  final String id;
  @override
  final String missedAttendanceId;
  @override
  final String missedLessonId;
  @override
  final String missedGroupId;
  @override
  final String missedGroupTitle;
  @override
  final String missedTopicTitle;
  @override
  final String targetLessonId;
  @override
  final String targetGroupId;
  @override
  final String targetGroupTitle;
  @override
  final String targetTopicTitle;
  @override
  final DateTime targetStartsAt;
  @override
  final DateTime targetEndsAt;
  @override
  final String studentId;
  @override
  final MakeupStatus status;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;
  @override
  final DateTime? cancelledAt;

  factory _$MakeupResponse([void Function(MakeupResponseBuilder)? updates]) =>
      (MakeupResponseBuilder()..update(updates))._build();

  _$MakeupResponse._(
      {required this.id,
      required this.missedAttendanceId,
      required this.missedLessonId,
      required this.missedGroupId,
      required this.missedGroupTitle,
      required this.missedTopicTitle,
      required this.targetLessonId,
      required this.targetGroupId,
      required this.targetGroupTitle,
      required this.targetTopicTitle,
      required this.targetStartsAt,
      required this.targetEndsAt,
      required this.studentId,
      required this.status,
      required this.createdAt,
      required this.updatedAt,
      this.cancelledAt})
      : super._();
  @override
  MakeupResponse rebuild(void Function(MakeupResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  MakeupResponseBuilder toBuilder() => MakeupResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is MakeupResponse &&
        id == other.id &&
        missedAttendanceId == other.missedAttendanceId &&
        missedLessonId == other.missedLessonId &&
        missedGroupId == other.missedGroupId &&
        missedGroupTitle == other.missedGroupTitle &&
        missedTopicTitle == other.missedTopicTitle &&
        targetLessonId == other.targetLessonId &&
        targetGroupId == other.targetGroupId &&
        targetGroupTitle == other.targetGroupTitle &&
        targetTopicTitle == other.targetTopicTitle &&
        targetStartsAt == other.targetStartsAt &&
        targetEndsAt == other.targetEndsAt &&
        studentId == other.studentId &&
        status == other.status &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt &&
        cancelledAt == other.cancelledAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, missedAttendanceId.hashCode);
    _$hash = $jc(_$hash, missedLessonId.hashCode);
    _$hash = $jc(_$hash, missedGroupId.hashCode);
    _$hash = $jc(_$hash, missedGroupTitle.hashCode);
    _$hash = $jc(_$hash, missedTopicTitle.hashCode);
    _$hash = $jc(_$hash, targetLessonId.hashCode);
    _$hash = $jc(_$hash, targetGroupId.hashCode);
    _$hash = $jc(_$hash, targetGroupTitle.hashCode);
    _$hash = $jc(_$hash, targetTopicTitle.hashCode);
    _$hash = $jc(_$hash, targetStartsAt.hashCode);
    _$hash = $jc(_$hash, targetEndsAt.hashCode);
    _$hash = $jc(_$hash, studentId.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jc(_$hash, cancelledAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'MakeupResponse')
          ..add('id', id)
          ..add('missedAttendanceId', missedAttendanceId)
          ..add('missedLessonId', missedLessonId)
          ..add('missedGroupId', missedGroupId)
          ..add('missedGroupTitle', missedGroupTitle)
          ..add('missedTopicTitle', missedTopicTitle)
          ..add('targetLessonId', targetLessonId)
          ..add('targetGroupId', targetGroupId)
          ..add('targetGroupTitle', targetGroupTitle)
          ..add('targetTopicTitle', targetTopicTitle)
          ..add('targetStartsAt', targetStartsAt)
          ..add('targetEndsAt', targetEndsAt)
          ..add('studentId', studentId)
          ..add('status', status)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt)
          ..add('cancelledAt', cancelledAt))
        .toString();
  }
}

class MakeupResponseBuilder
    implements Builder<MakeupResponse, MakeupResponseBuilder> {
  _$MakeupResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _missedAttendanceId;
  String? get missedAttendanceId => _$this._missedAttendanceId;
  set missedAttendanceId(String? missedAttendanceId) =>
      _$this._missedAttendanceId = missedAttendanceId;

  String? _missedLessonId;
  String? get missedLessonId => _$this._missedLessonId;
  set missedLessonId(String? missedLessonId) =>
      _$this._missedLessonId = missedLessonId;

  String? _missedGroupId;
  String? get missedGroupId => _$this._missedGroupId;
  set missedGroupId(String? missedGroupId) =>
      _$this._missedGroupId = missedGroupId;

  String? _missedGroupTitle;
  String? get missedGroupTitle => _$this._missedGroupTitle;
  set missedGroupTitle(String? missedGroupTitle) =>
      _$this._missedGroupTitle = missedGroupTitle;

  String? _missedTopicTitle;
  String? get missedTopicTitle => _$this._missedTopicTitle;
  set missedTopicTitle(String? missedTopicTitle) =>
      _$this._missedTopicTitle = missedTopicTitle;

  String? _targetLessonId;
  String? get targetLessonId => _$this._targetLessonId;
  set targetLessonId(String? targetLessonId) =>
      _$this._targetLessonId = targetLessonId;

  String? _targetGroupId;
  String? get targetGroupId => _$this._targetGroupId;
  set targetGroupId(String? targetGroupId) =>
      _$this._targetGroupId = targetGroupId;

  String? _targetGroupTitle;
  String? get targetGroupTitle => _$this._targetGroupTitle;
  set targetGroupTitle(String? targetGroupTitle) =>
      _$this._targetGroupTitle = targetGroupTitle;

  String? _targetTopicTitle;
  String? get targetTopicTitle => _$this._targetTopicTitle;
  set targetTopicTitle(String? targetTopicTitle) =>
      _$this._targetTopicTitle = targetTopicTitle;

  DateTime? _targetStartsAt;
  DateTime? get targetStartsAt => _$this._targetStartsAt;
  set targetStartsAt(DateTime? targetStartsAt) =>
      _$this._targetStartsAt = targetStartsAt;

  DateTime? _targetEndsAt;
  DateTime? get targetEndsAt => _$this._targetEndsAt;
  set targetEndsAt(DateTime? targetEndsAt) =>
      _$this._targetEndsAt = targetEndsAt;

  String? _studentId;
  String? get studentId => _$this._studentId;
  set studentId(String? studentId) => _$this._studentId = studentId;

  MakeupStatus? _status;
  MakeupStatus? get status => _$this._status;
  set status(MakeupStatus? status) => _$this._status = status;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  DateTime? _cancelledAt;
  DateTime? get cancelledAt => _$this._cancelledAt;
  set cancelledAt(DateTime? cancelledAt) => _$this._cancelledAt = cancelledAt;

  MakeupResponseBuilder() {
    MakeupResponse._defaults(this);
  }

  MakeupResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _missedAttendanceId = $v.missedAttendanceId;
      _missedLessonId = $v.missedLessonId;
      _missedGroupId = $v.missedGroupId;
      _missedGroupTitle = $v.missedGroupTitle;
      _missedTopicTitle = $v.missedTopicTitle;
      _targetLessonId = $v.targetLessonId;
      _targetGroupId = $v.targetGroupId;
      _targetGroupTitle = $v.targetGroupTitle;
      _targetTopicTitle = $v.targetTopicTitle;
      _targetStartsAt = $v.targetStartsAt;
      _targetEndsAt = $v.targetEndsAt;
      _studentId = $v.studentId;
      _status = $v.status;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _cancelledAt = $v.cancelledAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(MakeupResponse other) {
    _$v = other as _$MakeupResponse;
  }

  @override
  void update(void Function(MakeupResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  MakeupResponse build() => _build();

  _$MakeupResponse _build() {
    final _$result = _$v ??
        _$MakeupResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'MakeupResponse', 'id'),
          missedAttendanceId: BuiltValueNullFieldError.checkNotNull(
              missedAttendanceId, r'MakeupResponse', 'missedAttendanceId'),
          missedLessonId: BuiltValueNullFieldError.checkNotNull(
              missedLessonId, r'MakeupResponse', 'missedLessonId'),
          missedGroupId: BuiltValueNullFieldError.checkNotNull(
              missedGroupId, r'MakeupResponse', 'missedGroupId'),
          missedGroupTitle: BuiltValueNullFieldError.checkNotNull(
              missedGroupTitle, r'MakeupResponse', 'missedGroupTitle'),
          missedTopicTitle: BuiltValueNullFieldError.checkNotNull(
              missedTopicTitle, r'MakeupResponse', 'missedTopicTitle'),
          targetLessonId: BuiltValueNullFieldError.checkNotNull(
              targetLessonId, r'MakeupResponse', 'targetLessonId'),
          targetGroupId: BuiltValueNullFieldError.checkNotNull(
              targetGroupId, r'MakeupResponse', 'targetGroupId'),
          targetGroupTitle: BuiltValueNullFieldError.checkNotNull(
              targetGroupTitle, r'MakeupResponse', 'targetGroupTitle'),
          targetTopicTitle: BuiltValueNullFieldError.checkNotNull(
              targetTopicTitle, r'MakeupResponse', 'targetTopicTitle'),
          targetStartsAt: BuiltValueNullFieldError.checkNotNull(
              targetStartsAt, r'MakeupResponse', 'targetStartsAt'),
          targetEndsAt: BuiltValueNullFieldError.checkNotNull(
              targetEndsAt, r'MakeupResponse', 'targetEndsAt'),
          studentId: BuiltValueNullFieldError.checkNotNull(
              studentId, r'MakeupResponse', 'studentId'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'MakeupResponse', 'status'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'MakeupResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'MakeupResponse', 'updatedAt'),
          cancelledAt: cancelledAt,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
