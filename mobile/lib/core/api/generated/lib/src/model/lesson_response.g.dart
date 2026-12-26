// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'lesson_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$LessonResponse extends LessonResponse {
  @override
  final String id;
  @override
  final String groupId;
  @override
  final String planItemId;
  @override
  final String planItemTitle;
  @override
  final int planItemPosition;
  @override
  final String? teacherId;
  @override
  final DateTime startsAt;
  @override
  final DateTime endsAt;
  @override
  final LessonStatus status;
  @override
  final String format;
  @override
  final String? location;
  @override
  final String? meetingUrl;
  @override
  final DateTime? meetingLinkPublishedAt;
  @override
  final String? cancellationReason;
  @override
  final bool isRescheduled;
  @override
  final DateTime createdAt;
  @override
  final DateTime updatedAt;

  factory _$LessonResponse([void Function(LessonResponseBuilder)? updates]) =>
      (LessonResponseBuilder()..update(updates))._build();

  _$LessonResponse._(
      {required this.id,
      required this.groupId,
      required this.planItemId,
      required this.planItemTitle,
      required this.planItemPosition,
      this.teacherId,
      required this.startsAt,
      required this.endsAt,
      required this.status,
      required this.format,
      this.location,
      this.meetingUrl,
      this.meetingLinkPublishedAt,
      this.cancellationReason,
      required this.isRescheduled,
      required this.createdAt,
      required this.updatedAt})
      : super._();
  @override
  LessonResponse rebuild(void Function(LessonResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  LessonResponseBuilder toBuilder() => LessonResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is LessonResponse &&
        id == other.id &&
        groupId == other.groupId &&
        planItemId == other.planItemId &&
        planItemTitle == other.planItemTitle &&
        planItemPosition == other.planItemPosition &&
        teacherId == other.teacherId &&
        startsAt == other.startsAt &&
        endsAt == other.endsAt &&
        status == other.status &&
        format == other.format &&
        location == other.location &&
        meetingUrl == other.meetingUrl &&
        meetingLinkPublishedAt == other.meetingLinkPublishedAt &&
        cancellationReason == other.cancellationReason &&
        isRescheduled == other.isRescheduled &&
        createdAt == other.createdAt &&
        updatedAt == other.updatedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, groupId.hashCode);
    _$hash = $jc(_$hash, planItemId.hashCode);
    _$hash = $jc(_$hash, planItemTitle.hashCode);
    _$hash = $jc(_$hash, planItemPosition.hashCode);
    _$hash = $jc(_$hash, teacherId.hashCode);
    _$hash = $jc(_$hash, startsAt.hashCode);
    _$hash = $jc(_$hash, endsAt.hashCode);
    _$hash = $jc(_$hash, status.hashCode);
    _$hash = $jc(_$hash, format.hashCode);
    _$hash = $jc(_$hash, location.hashCode);
    _$hash = $jc(_$hash, meetingUrl.hashCode);
    _$hash = $jc(_$hash, meetingLinkPublishedAt.hashCode);
    _$hash = $jc(_$hash, cancellationReason.hashCode);
    _$hash = $jc(_$hash, isRescheduled.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, updatedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'LessonResponse')
          ..add('id', id)
          ..add('groupId', groupId)
          ..add('planItemId', planItemId)
          ..add('planItemTitle', planItemTitle)
          ..add('planItemPosition', planItemPosition)
          ..add('teacherId', teacherId)
          ..add('startsAt', startsAt)
          ..add('endsAt', endsAt)
          ..add('status', status)
          ..add('format', format)
          ..add('location', location)
          ..add('meetingUrl', meetingUrl)
          ..add('meetingLinkPublishedAt', meetingLinkPublishedAt)
          ..add('cancellationReason', cancellationReason)
          ..add('isRescheduled', isRescheduled)
          ..add('createdAt', createdAt)
          ..add('updatedAt', updatedAt))
        .toString();
  }
}

class LessonResponseBuilder
    implements Builder<LessonResponse, LessonResponseBuilder> {
  _$LessonResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _groupId;
  String? get groupId => _$this._groupId;
  set groupId(String? groupId) => _$this._groupId = groupId;

  String? _planItemId;
  String? get planItemId => _$this._planItemId;
  set planItemId(String? planItemId) => _$this._planItemId = planItemId;

  String? _planItemTitle;
  String? get planItemTitle => _$this._planItemTitle;
  set planItemTitle(String? planItemTitle) =>
      _$this._planItemTitle = planItemTitle;

  int? _planItemPosition;
  int? get planItemPosition => _$this._planItemPosition;
  set planItemPosition(int? planItemPosition) =>
      _$this._planItemPosition = planItemPosition;

  String? _teacherId;
  String? get teacherId => _$this._teacherId;
  set teacherId(String? teacherId) => _$this._teacherId = teacherId;

  DateTime? _startsAt;
  DateTime? get startsAt => _$this._startsAt;
  set startsAt(DateTime? startsAt) => _$this._startsAt = startsAt;

  DateTime? _endsAt;
  DateTime? get endsAt => _$this._endsAt;
  set endsAt(DateTime? endsAt) => _$this._endsAt = endsAt;

  LessonStatus? _status;
  LessonStatus? get status => _$this._status;
  set status(LessonStatus? status) => _$this._status = status;

  String? _format;
  String? get format => _$this._format;
  set format(String? format) => _$this._format = format;

  String? _location;
  String? get location => _$this._location;
  set location(String? location) => _$this._location = location;

  String? _meetingUrl;
  String? get meetingUrl => _$this._meetingUrl;
  set meetingUrl(String? meetingUrl) => _$this._meetingUrl = meetingUrl;

  DateTime? _meetingLinkPublishedAt;
  DateTime? get meetingLinkPublishedAt => _$this._meetingLinkPublishedAt;
  set meetingLinkPublishedAt(DateTime? meetingLinkPublishedAt) =>
      _$this._meetingLinkPublishedAt = meetingLinkPublishedAt;

  String? _cancellationReason;
  String? get cancellationReason => _$this._cancellationReason;
  set cancellationReason(String? cancellationReason) =>
      _$this._cancellationReason = cancellationReason;

  bool? _isRescheduled;
  bool? get isRescheduled => _$this._isRescheduled;
  set isRescheduled(bool? isRescheduled) =>
      _$this._isRescheduled = isRescheduled;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _updatedAt;
  DateTime? get updatedAt => _$this._updatedAt;
  set updatedAt(DateTime? updatedAt) => _$this._updatedAt = updatedAt;

  LessonResponseBuilder() {
    LessonResponse._defaults(this);
  }

  LessonResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _groupId = $v.groupId;
      _planItemId = $v.planItemId;
      _planItemTitle = $v.planItemTitle;
      _planItemPosition = $v.planItemPosition;
      _teacherId = $v.teacherId;
      _startsAt = $v.startsAt;
      _endsAt = $v.endsAt;
      _status = $v.status;
      _format = $v.format;
      _location = $v.location;
      _meetingUrl = $v.meetingUrl;
      _meetingLinkPublishedAt = $v.meetingLinkPublishedAt;
      _cancellationReason = $v.cancellationReason;
      _isRescheduled = $v.isRescheduled;
      _createdAt = $v.createdAt;
      _updatedAt = $v.updatedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(LessonResponse other) {
    _$v = other as _$LessonResponse;
  }

  @override
  void update(void Function(LessonResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  LessonResponse build() => _build();

  _$LessonResponse _build() {
    final _$result = _$v ??
        _$LessonResponse._(
          id: BuiltValueNullFieldError.checkNotNull(
              id, r'LessonResponse', 'id'),
          groupId: BuiltValueNullFieldError.checkNotNull(
              groupId, r'LessonResponse', 'groupId'),
          planItemId: BuiltValueNullFieldError.checkNotNull(
              planItemId, r'LessonResponse', 'planItemId'),
          planItemTitle: BuiltValueNullFieldError.checkNotNull(
              planItemTitle, r'LessonResponse', 'planItemTitle'),
          planItemPosition: BuiltValueNullFieldError.checkNotNull(
              planItemPosition, r'LessonResponse', 'planItemPosition'),
          teacherId: teacherId,
          startsAt: BuiltValueNullFieldError.checkNotNull(
              startsAt, r'LessonResponse', 'startsAt'),
          endsAt: BuiltValueNullFieldError.checkNotNull(
              endsAt, r'LessonResponse', 'endsAt'),
          status: BuiltValueNullFieldError.checkNotNull(
              status, r'LessonResponse', 'status'),
          format: BuiltValueNullFieldError.checkNotNull(
              format, r'LessonResponse', 'format'),
          location: location,
          meetingUrl: meetingUrl,
          meetingLinkPublishedAt: meetingLinkPublishedAt,
          cancellationReason: cancellationReason,
          isRescheduled: BuiltValueNullFieldError.checkNotNull(
              isRescheduled, r'LessonResponse', 'isRescheduled'),
          createdAt: BuiltValueNullFieldError.checkNotNull(
              createdAt, r'LessonResponse', 'createdAt'),
          updatedAt: BuiltValueNullFieldError.checkNotNull(
              updatedAt, r'LessonResponse', 'updatedAt'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
