// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'lesson_meeting_link_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$LessonMeetingLinkRequest extends LessonMeetingLinkRequest {
  @override
  final String meetingUrl;

  factory _$LessonMeetingLinkRequest(
          [void Function(LessonMeetingLinkRequestBuilder)? updates]) =>
      (LessonMeetingLinkRequestBuilder()..update(updates))._build();

  _$LessonMeetingLinkRequest._({required this.meetingUrl}) : super._();
  @override
  LessonMeetingLinkRequest rebuild(
          void Function(LessonMeetingLinkRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  LessonMeetingLinkRequestBuilder toBuilder() =>
      LessonMeetingLinkRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is LessonMeetingLinkRequest && meetingUrl == other.meetingUrl;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, meetingUrl.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'LessonMeetingLinkRequest')
          ..add('meetingUrl', meetingUrl))
        .toString();
  }
}

class LessonMeetingLinkRequestBuilder
    implements
        Builder<LessonMeetingLinkRequest, LessonMeetingLinkRequestBuilder> {
  _$LessonMeetingLinkRequest? _$v;

  String? _meetingUrl;
  String? get meetingUrl => _$this._meetingUrl;
  set meetingUrl(String? meetingUrl) => _$this._meetingUrl = meetingUrl;

  LessonMeetingLinkRequestBuilder() {
    LessonMeetingLinkRequest._defaults(this);
  }

  LessonMeetingLinkRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _meetingUrl = $v.meetingUrl;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(LessonMeetingLinkRequest other) {
    _$v = other as _$LessonMeetingLinkRequest;
  }

  @override
  void update(void Function(LessonMeetingLinkRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  LessonMeetingLinkRequest build() => _build();

  _$LessonMeetingLinkRequest _build() {
    final _$result = _$v ??
        _$LessonMeetingLinkRequest._(
          meetingUrl: BuiltValueNullFieldError.checkNotNull(
              meetingUrl, r'LessonMeetingLinkRequest', 'meetingUrl'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
