// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'group_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$GroupResponse extends GroupResponse {
  @override
  final String id;
  @override
  final String courseId;
  @override
  final String branchId;
  @override
  final String title;
  @override
  final GroupStatus status;
  @override
  final Date startDate;
  @override
  final Date? endDate;
  @override
  final int capacity;
  @override
  final String rateCoefficient;
  @override
  final int? planVersion;
  @override
  final String? academicHeadId;
  @override
  final bool isPublic;
  @override
  final String? cancellationReason;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;
  @override
  final BuiltList<GroupScheduleSlotResponse> scheduleSlots;
  @override
  final BuiltList<GroupTeacherResponse> teachers;

  factory _$GroupResponse([void Function(GroupResponseBuilder)? updates]) =>
      (GroupResponseBuilder()..update(updates))._build();

  _$GroupResponse._(
      {required this.id,
      required this.courseId,
      required this.branchId,
      required this.title,
      required this.status,
      required this.startDate,
      this.endDate,
      required this.capacity,
      required this.rateCoefficient,
      this.planVersion,
      this.academicHeadId,
      required this.isPublic,
      this.cancellationReason,
      required this.createdAt,
      required this.updatedAt,
      required this.scheduleSlots,
      required this.teachers})
      : super._();
  @override
  GroupResponse rebuild(void Function(GroupResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  GroupResponseBuilder toBuilder() => GroupResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is GroupResponse &&
        id == other.id &&
        courseId == other.courseId &&
        branchId == other.branchId &&
        title == other.title &&
        status == other.status &&
        startDate == other.startDate &&
        endDate == other.endDate &&
        capacity == other.capacity &&
        rateCoefficient == other.rateCoefficient &&
        planVersion == other.planVersion &&
        academicHeadId == other.academicHeadId &&
        isPublic == other.isPublic &&
        cancellationReason == other.cancellationReason &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt &&
        scheduleSlots == other.scheduleSlots &&
        teachers == other.teachers;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, courseId.hashCode);
    _$hash = $jc(_$hash, branchId.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, startDate.hashCode);
    _$hash = $jc(_$hash, endDate.hashCode);
    _$hash = $jc(_$hash, capacity.hashCode);
    _$hash = $jc(_$hash, rateCoefficient.hashCode);
    _$hash = $jc(_$hash, planVersion.hashCode);
    _$hash = $jc(_$hash, academicHeadId.hashCode);
    _$hash = $jc(_$hash, isPublic.hashCode);
    _$hash = $jc(_$hash, cancellationReason.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jc(_$hash, scheduleSlots.hashCode);
    _$hash = $jc(_$hash, teachers.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'GroupResponse')
          ..add('id', id)
          ..add('courseId', courseId)
          ..add('branchId', branchId)
          ..add('title', title)
          ..add('status', status)
          ..add('startDate', startDate)
          ..add('endDate', endDate)
          ..add('capacity', capacity)
          ..add('rateCoefficient', rateCoefficient)
          ..add('planVersion', planVersion)
          ..add('academicHeadId', academicHeadId)
          ..add('isPublic', isPublic)
          ..add('cancellationReason', cancellationReason)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt)
          ..add('scheduleSlots', scheduleSlots)
          ..add('teachers', teachers))
        .toString();
  }
}

class GroupResponseBuilder
    implements Builder<GroupResponse, GroupResponseBuilder> {
  _$GroupResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _courseId;
  String? get courseId => _$this._courseId;
  set courseId(String? courseId) => _$this._courseId = courseId;

  String? _branchId;
  String? get branchId => _$this._branchId;
  set branchId(String? branchId) => _$this._branchId = branchId;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  GroupStatus? _status;
  GroupStatus? get status => _$this._status;
  set status(GroupStatus? status) => _$this._status = status;

  Date? _startDate;
  Date? get startDate => _$this._startDate;
  set startDate(Date? startDate) => _$this._startDate = startDate;

  Date? _endDate;
  Date? get endDate => _$this._endDate;
  set endDate(Date? endDate) => _$this._endDate = endDate;

  int? _capacity;
  int? get capacity => _$this._capacity;
  set capacity(int? capacity) => _$this._capacity = capacity;

  String? _rateCoefficient;
  String? get rateCoefficient => _$this._rateCoefficient;
  set rateCoefficient(String? rateCoefficient) =>
      _$this._rateCoefficient = rateCoefficient;

  int? _planVersion;
  int? get planVersion => _$this._planVersion;
  set planVersion(int? planVersion) => _$this._planVersion = planVersion;

  String? _academicHeadId;
  String? get academicHeadId => _$this._academicHeadId;
  set academicHeadId(String? academicHeadId) =>
      _$this._academicHeadId = academicHeadId;

  bool? _isPublic;
  bool? get isPublic => _$this._isPublic;
  set isPublic(bool? isPublic) => _$this._isPublic = isPublic;

  String? _cancellationReason;
  String? get cancellationReason => _$this._cancellationReason;
  set cancellationReason(String? cancellationReason) =>
      _$this._cancellationReason = cancellationReason;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  ListBuilder<GroupScheduleSlotResponse>? _scheduleSlots;
  ListBuilder<GroupScheduleSlotResponse> get scheduleSlots =>
      _$this._scheduleSlots ??= ListBuilder<GroupScheduleSlotResponse>();
  set scheduleSlots(ListBuilder<GroupScheduleSlotResponse>? scheduleSlots) =>
      _$this._scheduleSlots = scheduleSlots;

  ListBuilder<GroupTeacherResponse>? _teachers;
  ListBuilder<GroupTeacherResponse> get teachers =>
      _$this._teachers ??= ListBuilder<GroupTeacherResponse>();
  set teachers(ListBuilder<GroupTeacherResponse>? teachers) =>
      _$this._teachers = teachers;

  GroupResponseBuilder() {
    GroupResponse._defaults(this);
  }

  GroupResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _courseId = $v.courseId;
      _branchId = $v.branchId;
      _title = $v.title;
      _status = $v.status;
      _startDate = $v.startDate;
      _endDate = $v.endDate;
      _capacity = $v.capacity;
      _rateCoefficient = $v.rateCoefficient;
      _planVersion = $v.planVersion;
      _academicHeadId = $v.academicHeadId;
      _isPublic = $v.isPublic;
      _cancellationReason = $v.cancellationReason;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _scheduleSlots = $v.scheduleSlots.toBuilder();
      _teachers = $v.teachers.toBuilder();
      _$v = null;
    }
    return this;
  }

  @override
  void replace(GroupResponse other) {
    _$v = other as _$GroupResponse;
  }

  @override
  void update(void Function(GroupResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  GroupResponse build() => _build();

  _$GroupResponse _build() {
    _$GroupResponse _$result;
    try {
      _$result = _$v ??
          _$GroupResponse._(
            id: BuiltValueNullFieldError.checkNotNull(
                id, r'GroupResponse', 'id'),
            courseId: BuiltValueNullFieldError.checkNotNull(
                courseId, r'GroupResponse', 'courseId'),
            branchId: BuiltValueNullFieldError.checkNotNull(
                branchId, r'GroupResponse', 'branchId'),
            title: BuiltValueNullFieldError.checkNotNull(
                title, r'GroupResponse', 'title'),
            status: BuiltValueNullFieldError.checkNotNull(
                status, r'GroupResponse', 'status'),
            startDate: BuiltValueNullFieldError.checkNotNull(
                startDate, r'GroupResponse', 'startDate'),
            endDate: endDate,
            capacity: BuiltValueNullFieldError.checkNotNull(
                capacity, r'GroupResponse', 'capacity'),
            rateCoefficient: BuiltValueNullFieldError.checkNotNull(
                rateCoefficient, r'GroupResponse', 'rateCoefficient'),
            planVersion: planVersion,
            academicHeadId: academicHeadId,
            isPublic: BuiltValueNullFieldError.checkNotNull(
                isPublic, r'GroupResponse', 'isPublic'),
            cancellationReason: cancellationReason,
            createdAt: BuiltValueNullFieldError.checkNotNull(
                createdAt, r'GroupResponse', 'createdAt'),
            updatedAt: BuiltValueNullFieldError.checkNotNull(
                updatedAt, r'GroupResponse', 'updatedAt'),
            scheduleSlots: scheduleSlots.build(),
            teachers: teachers.build(),
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'scheduleSlots';
        scheduleSlots.build();
        _$failedField = 'teachers';
        teachers.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'GroupResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
