// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'group_schedule_slot_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$GroupScheduleSlotResponse extends GroupScheduleSlotResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final int weekday;
  @override
  final String startsLocalTime;
  @override
  final int durationMinutes;
  @override
  final String format;
  @override
  final String? location;
  @override
  final String? meetingUrl;

  factory _$GroupScheduleSlotResponse(
          [void Function(GroupScheduleSlotResponseBuilder)? updates]) =>
      (GroupScheduleSlotResponseBuilder()..update(updates))._build();

  _$GroupScheduleSlotResponse._(
      {required this.id,
      required this.groupId,
      required this.weekday,
      required this.startsLocalTime,
      required this.durationMinutes,
      required this.format,
      this.location,
      this.meetingUrl})
      : super._();
  @override
  GroupScheduleSlotResponse rebuild(
          void Function(GroupScheduleSlotResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  GroupScheduleSlotResponseBuilder toBuilder() =>
      GroupScheduleSlotResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is GroupScheduleSlotResponse &&
        id == other.id &&
        groupId == other.groupId &&
        weekday == other.weekday &&
        startsLocalTime == other.startsLocalTime &&
        durationMinutes == other.durationMinutes &&
        format == other.format &&
        location == other.location &&
        meetingUrl == other.meetingUrl;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, weekday.hashCode);
    _$hash = $jc(_$hash, startsLocalTime.hashCode);
    _$hash = $jc(_$hash, durationMinutes.hashCode);
    _$hash = $jc(_$hash, format.hashCode);
    _$hash = $jc(_$hash, location.hashCode);
    _$hash = $jc(_$hash, meetingUrl.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'GroupScheduleSlotResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('weekday', weekday)
          ..add('startsLocalTime', startsLocalTime)
          ..add('durationMinutes', durationMinutes)
          ..add('format', format)
          ..add('location', location)
          ..add('meetingUrl', meetingUrl))
        .toString();
  }
}

class GroupScheduleSlotResponseBuilder
    implements
        Builder<GroupScheduleSlotResponse, GroupScheduleSlotResponseBuilder> {
  _$GroupScheduleSlotResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  int? _weekday;
  int? get weekday => _$this._weekday;
  set weekday(int? weekday) => _$this._weekday = weekday;

  String? _startsLocalTime;
  String? get startsLocalTime => _$this._startsLocalTime;
  set startsLocalTime(String? startsLocalTime) =>
      _$this._startsLocalTime = startsLocalTime;

  int? _durationMinutes;
  int? get durationMinutes => _$this._durationMinutes;
  set durationMinutes(int? durationMinutes) =>
      _$this._durationMinutes = durationMinutes;

  String? _format;
  String? get format => _$this._format;
  set format(String? format) => _$this._format = format;

  String? _location;
  String? get location => _$this._location;
  set location(String? location) => _$this._location = location;

  String? _meetingUrl;
  String? get meetingUrl => _$this._meetingUrl;
  set meetingUrl(String? meetingUrl) => _$this._meetingUrl = meetingUrl;

  GroupScheduleSlotResponseBuilder() {
    GroupScheduleSlotResponse._defaults(this);
  }

  GroupScheduleSlotResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _weekday = $v.weekday;
      _startsLocalTime = $v.startsLocalTime;
      _durationMinutes = $v.durationMinutes;
      _format = $v.format;
      _location = $v.location;
      _meetingUrl = $v.meetingUrl;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(GroupScheduleSlotResponse other) {
    _$v = other as _$GroupScheduleSlotResponse;
  }

  @override
  void update(void Function(GroupScheduleSlotResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  GroupScheduleSlotResponse build() => _build();

  _$GroupScheduleSlotResponse _build() {
    final _$result = _$v ??
        _$GroupScheduleSlotResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'GroupScheduleSlotResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'GroupScheduleSlotResponse', 'groupId'),
          weekday: BuiltValueNullFieldError.checkNotNull(
              weekday, r'GroupScheduleSlotResponse', 'weekday'),
          startsLocalTime: BuiltValueNullFieldError.checkNotNull(
              startsLocalTime, r'GroupScheduleSlotResponse', 'startsLocalTime'),
          durationMinutes: BuiltValueNullFieldError.checkNotNull(
              durationMinutes, r'GroupScheduleSlotResponse', 'durationMinutes'),
          format: BuiltValueNullFieldError.checkNotNull(
              format, r'GroupScheduleSlotResponse', 'format'),
          location: location,
          meetingUrl: meetingUrl,
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
