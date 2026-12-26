// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'makeup_available_slot_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$MakeupAvailableSlotResponse extends MakeupAvailableSlotResponse {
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
  final String format;
  @override
  final String? location;
  @override
  final String? meetingUrl;
  @override
  final int freePlaces;

  factory _$MakeupAvailableSlotResponse(
          [void Function(MakeupAvailableSlotResponseBuilder)? updates]) =>
      (MakeupAvailableSlotResponseBuilder()..update(updates))._build();

  _$MakeupAvailableSlotResponse._(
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
      required this.format,
      this.location,
      this.meetingUrl,
      required this.freePlaces})
      : super._();
  @override
  MakeupAvailableSlotResponse rebuild(
          void Function(MakeupAvailableSlotResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  MakeupAvailableSlotResponseBuilder toBuilder() =>
      MakeupAvailableSlotResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is MakeupAvailableSlotResponse &&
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
        format == other.format &&
        location == other.location &&
        meetingUrl == other.meetingUrl &&
        freePlaces == other.freePlaces;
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
    _$hash = $jc(_$hash, format.hashCode);
    _$hash = $jc(_$hash, location.hashCode);
    _$hash = $jc(_$hash, meetingUrl.hashCode);
    _$hash = $jc(_$hash, freePlaces.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'MakeupAvailableSlotResponse')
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
          ..add('format', format)
          ..add('location', location)
          ..add('meetingUrl', meetingUrl)
          ..add('freePlaces', freePlaces))
        .toString();
  }
}

class MakeupAvailableSlotResponseBuilder
    implements
        Builder<MakeupAvailableSlotResponse,
            MakeupAvailableSlotResponseBuilder> {
  _$MakeupAvailableSlotResponse? _$v;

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

  String? _format;
  String? get format => _$this._format;
  set format(String? format) => _$this._format = format;

  String? _location;
  String? get location => _$this._location;
  set location(String? location) => _$this._location = location;

  String? _meetingUrl;
  String? get meetingUrl => _$this._meetingUrl;
  set meetingUrl(String? meetingUrl) => _$this._meetingUrl = meetingUrl;

  int? _freePlaces;
  int? get freePlaces => _$this._freePlaces;
  set freePlaces(int? freePlaces) => _$this._freePlaces = freePlaces;

  MakeupAvailableSlotResponseBuilder() {
    MakeupAvailableSlotResponse._defaults(this);
  }

  MakeupAvailableSlotResponseBuilder get _$this {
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
      _format = $v.format;
      _location = $v.location;
      _meetingUrl = $v.meetingUrl;
      _freePlaces = $v.freePlaces;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(MakeupAvailableSlotResponse other) {
    _$v = other as _$MakeupAvailableSlotResponse;
  }

  @override
  void update(void Function(MakeupAvailableSlotResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  MakeupAvailableSlotResponse build() => _build();

  _$MakeupAvailableSlotResponse _build() {
    final _$result = _$v ??
        _$MakeupAvailableSlotResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'MakeupAvailableSlotResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'MakeupAvailableSlotResponse', 'groupId'),
          groupTitle: BuiltValueNullFieldError.checkNotNull(
              groupTitle, r'MakeupAvailableSlotResponse', 'groupTitle'),
          courseId: BuiltValueNullFieldError.checkNotNull(
              courseId, r'MakeupAvailableSlotResponse', 'courseId'),
          courseTitle: BuiltValueNullFieldError.checkNotNull(
              courseTitle, r'MakeupAvailableSlotResponse', 'courseTitle'),
          planItemId: BuiltValueNullFieldError.checkNotNull(
              planItemId, r'MakeupAvailableSlotResponse', 'planItemId'),
          topicTitle: BuiltValueNullFieldError.checkNotNull(
              topicTitle, r'MakeupAvailableSlotResponse', 'topicTitle'),
          branchId: BuiltValueNullFieldError.checkNotNull(
              branchId, r'MakeupAvailableSlotResponse', 'branchId'),
          branchName: BuiltValueNullFieldError.checkNotNull(
              branchName, r'MakeupAvailableSlotResponse', 'branchName'),
          startsAt: BuiltValueNullFieldError.checkNotNull(
              startsAt, r'MakeupAvailableSlotResponse', 'startsAt'),
          endsAt: BuiltValueNullFieldError.checkNotNull(
              endsAt, r'MakeupAvailableSlotResponse', 'endsAt'),
          format: BuiltValueNullFieldError.checkNotNull(
              format, r'MakeupAvailableSlotResponse', 'format'),
          location: location,
          meetingUrl: meetingUrl,
          freePlaces: BuiltValueNullFieldError.checkNotNull(
              freePlaces, r'MakeupAvailableSlotResponse', 'freePlaces'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
