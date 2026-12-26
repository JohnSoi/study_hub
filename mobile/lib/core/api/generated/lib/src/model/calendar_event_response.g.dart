// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'calendar_event_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$CalendarEventResponse extends CalendarEventResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final String groupTitle;
  @override
  final String courseId;
  @override
  final String courseTitle;
  @override
  final String planItemId;
  @override
  final String topicTitle;
  @override
  final String branchId;
  @override
  final String branchName;
  @override
  final DateTime startsAt;
  @override
  final DateTime endsAt;
  @override
  final String timezone;
  @override
  final String format;
  @override
  final String? location;
  @override
  final String? meetingUrl;
  @override
  final LessonStatus status;
  @override
  final bool isRescheduled;
  @override
  final String? cancellationReason;

  factory _$CalendarEventResponse(
          [void Function(CalendarEventResponseBuilder)? updates]) =>
      (CalendarEventResponseBuilder()..update(updates))._build();

  _$CalendarEventResponse._(
      {required this.id,
      required this.groupId,
      required this.groupTitle,
      required this.courseId,
      required this.courseTitle,
      required this.planItemId,
      required this.topicTitle,
      required this.branchId,
      required this.branchName,
      required this.startsAt,
      required this.endsAt,
      required this.timezone,
      required this.format,
      this.location,
      this.meetingUrl,
      required this.status,
      required this.isRescheduled,
      this.cancellationReason})
      : super._();
  @override
  CalendarEventResponse rebuild(
          void Function(CalendarEventResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  CalendarEventResponseBuilder toBuilder() =>
      CalendarEventResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is CalendarEventResponse &&
        id == other.id &&
        groupId == other.groupId &&
        groupTitle == other.groupTitle &&
        courseId == other.courseId &&
        courseTitle == other.courseTitle &&
        planItemId == other.planItemId &&
        topicTitle == other.topicTitle &&
        branchId == other.branchId &&
        branchName == other.branchName &&
        startsAt == other.startsAt &&
        endsAt == other.endsAt &&
        timezone == other.timezone &&
        format == other.format &&
        location == other.location &&
        meetingUrl == other.meetingUrl &&
        status == other.status &&
        isRescheduled == other.isRescheduled &&
        cancellationReason == other.cancellationReason;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, groupTitle.hashCode);
    _$hash = $jc(_$hash, courseId.hashCode);
    _$hash = $jc(_$hash, courseTitle.hashCode);
    _$hash = $jc(_$hash, planItemId.hashCode);
    _$hash = $jc(_$hash, topicTitle.hashCode);
    _$hash = $jc(_$hash, branchId.hashCode);
    _$hash = $jc(_$hash, branchName.hashCode);
    _$hash = $jc(_$hash, startsAt.hashCode);
    _$hash = $jc(_$hash, endsAt.hashCode);
    _$hash = $jc(_$hash, timezone.hashCode);
    _$hash = $jc(_$hash, format.hashCode);
    _$hash = $jc(_$hash, location.hashCode);
    _$hash = $jc(_$hash, meetingUrl.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, isRescheduled.hashCode);
    _$hash = $jc(_$hash, cancellationReason.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'CalendarEventResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('groupTitle', groupTitle)
          ..add('courseId', courseId)
          ..add('courseTitle', courseTitle)
          ..add('planItemId', planItemId)
          ..add('topicTitle', topicTitle)
          ..add('branchId', branchId)
          ..add('branchName', branchName)
          ..add('startsAt', startsAt)
          ..add('endsAt', endsAt)
          ..add('timezone', timezone)
          ..add('format', format)
          ..add('location', location)
          ..add('meetingUrl', meetingUrl)
          ..add('status', status)
          ..add('isRescheduled', isRescheduled)
          ..add('cancellationReason', cancellationReason))
        .toString();
  }
}

class CalendarEventResponseBuilder
    implements Builder<CalendarEventResponse, CalendarEventResponseBuilder> {
  _$CalendarEventResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _groupTitle;
  String? get groupTitle => _$this._groupTitle;
  set groupTitle(String? groupTitle) => _$this._groupTitle = groupTitle;

  String? _courseId;
  String? get courseId => _$this._courseId;
  set courseId(String? courseId) => _$this._courseId = courseId;

  String? _courseTitle;
  String? get courseTitle => _$this._courseTitle;
  set courseTitle(String? courseTitle) => _$this._courseTitle = courseTitle;

  String? _planItemId;
  String? get planItemId => _$this._planItemId;
  set planItemId(String? planItemId) => _$this._planItemId = planItemId;

  String? _topicTitle;
  String? get topicTitle => _$this._topicTitle;
  set topicTitle(String? topicTitle) => _$this._topicTitle = topicTitle;

  String? _branchId;
  String? get branchId => _$this._branchId;
  set branchId(String? branchId) => _$this._branchId = branchId;

  String? _branchName;
  String? get branchName => _$this._branchName;
  set branchName(String? branchName) => _$this._branchName = branchName;

  DateTime? _startsAt;
  DateTime? get startsAt => _$this._startsAt;
  set startsAt(DateTime? startsAt) => _$this._startsAt = startsAt;

  DateTime? _endsAt;
  DateTime? get endsAt => _$this._endsAt;
  set endsAt(DateTime? endsAt) => _$this._endsAt = endsAt;

  String? _timezone;
  String? get timezone => _$this._timezone;
  set timezone(String? timezone) => _$this._timezone = timezone;

  String? _format;
  String? get format => _$this._format;
  set format(String? format) => _$this._format = format;

  String? _location;
  String? get location => _$this._location;
  set location(String? location) => _$this._location = location;

  String? _meetingUrl;
  String? get meetingUrl => _$this._meetingUrl;
  set meetingUrl(String? meetingUrl) => _$this._meetingUrl = meetingUrl;

  LessonStatus? _status;
  LessonStatus? get status => _$this._status;
  set status(LessonStatus? status) => _$this._status = status;

  bool? _isRescheduled;
  bool? get isRescheduled => _$this._isRescheduled;
  set isRescheduled(bool? isRescheduled) =>
      _$this._isRescheduled = isRescheduled;

  String? _cancellationReason;
  String? get cancellationReason => _$this._cancellationReason;
  set cancellationReason(String? cancellationReason) =>
      _$this._cancellationReason = cancellationReason;

  CalendarEventResponseBuilder() {
    CalendarEventResponse._defaults(this);
  }

  CalendarEventResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _groupTitle = $v.groupTitle;
      _courseId = $v.courseId;
      _courseTitle = $v.courseTitle;
      _planItemId = $v.planItemId;
      _topicTitle = $v.topicTitle;
      _branchId = $v.branchId;
      _branchName = $v.branchName;
      _startsAt = $v.startsAt;
      _endsAt = $v.endsAt;
      _timezone = $v.timezone;
      _format = $v.format;
      _location = $v.location;
      _meetingUrl = $v.meetingUrl;
      _status = $v.status;
      _isRescheduled = $v.isRescheduled;
      _cancellationReason = $v.cancellationReason;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(CalendarEventResponse other) {
    _$v = other as _$CalendarEventResponse;
  }

  @override
  void update(void Function(CalendarEventResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  CalendarEventResponse build() => _build();

  _$CalendarEventResponse _build() {
    final _$result = _$v ??
        _$CalendarEventResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'CalendarEventResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'CalendarEventResponse', 'groupId'),
          groupTitle: BuiltValueNullFieldError.checkNotNull(
              groupTitle, r'CalendarEventResponse', 'groupTitle'),
          courseId: BuiltValueNullFieldError.checkNotNull(
              courseId, r'CalendarEventResponse', 'courseId'),
          courseTitle: BuiltValueNullFieldError.checkNotNull(
              courseTitle, r'CalendarEventResponse', 'courseTitle'),
          planItemId: BuiltValueNullFieldError.checkNotNull(
              planItemId, r'CalendarEventResponse', 'planItemId'),
          topicTitle: BuiltValueNullFieldError.checkNotNull(
              topicTitle, r'CalendarEventResponse', 'topicTitle'),
          branchId: BuiltValueNullFieldError.checkNotNull(
              branchId, r'CalendarEventResponse', 'branchId'),
          branchName: BuiltValueNullFieldError.checkNotNull(
              branchName, r'CalendarEventResponse', 'branchName'),
          startsAt: BuiltValueNullFieldError.checkNotNull(
              startsAt, r'CalendarEventResponse', 'startsAt'),
          endsAt: BuiltValueNullFieldError.checkNotNull(
              endsAt, r'CalendarEventResponse', 'endsAt'),
          timezone: BuiltValueNullFieldError.checkNotNull(
              timezone, r'CalendarEventResponse', 'timezone'),
          format: BuiltValueNullFieldError.checkNotNull(
              format, r'CalendarEventResponse', 'format'),
          location: location,
          meetingUrl: meetingUrl,
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'CalendarEventResponse', 'status'),
          isRescheduled: BuiltValueNullFieldError.checkNotNull(
              isRescheduled, r'CalendarEventResponse', 'isRescheduled'),
          cancellationReason: cancellationReason,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
