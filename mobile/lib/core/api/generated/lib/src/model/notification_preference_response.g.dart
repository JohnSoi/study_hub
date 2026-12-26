// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notification_preference_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$NotificationPreferenceResponse extends NotificationPreferenceResponse {
  @override
  final String eventType;
  @override
  final NotificationChannel channel;
  @override
  final bool enabled;

  factory _$NotificationPreferenceResponse(
          [void Function(NotificationPreferenceResponseBuilder)? updates]) =>
      (NotificationPreferenceResponseBuilder()..update(updates))._build();

  _$NotificationPreferenceResponse._(
      {required this.eventType, required this.channel, required this.enabled})
      : super._();
  @override
  NotificationPreferenceResponse rebuild(
          void Function(NotificationPreferenceResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  NotificationPreferenceResponseBuilder toBuilder() =>
      NotificationPreferenceResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is NotificationPreferenceResponse &&
        eventType == other.eventType &&
        channel == other.channel &&
        enabled == other.enabled;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, eventType.hashCode);
    _$hash = $jc(_$hash, channel.hashCode);
    _$hash = $jc(_$hash, enabled.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'NotificationPreferenceResponse')
          ..add('eventType', eventType)
          ..add('channel', channel)
          ..add('enabled', enabled))
        .toString();
  }
}

class NotificationPreferenceResponseBuilder
    implements
        Builder<NotificationPreferenceResponse,
            NotificationPreferenceResponseBuilder> {
  _$NotificationPreferenceResponse? _$v;

  String? _eventType;
  String? get eventType => _$this._eventType;
  set eventType(String? eventType) => _$this._eventType = eventType;

  NotificationChannel? _channel;
  NotificationChannel? get channel => _$this._channel;
  set channel(NotificationChannel? channel) => _$this._channel = channel;

  bool? _enabled;
  bool? get enabled => _$this._enabled;
  set enabled(bool? enabled) => _$this._enabled = enabled;

  NotificationPreferenceResponseBuilder() {
    NotificationPreferenceResponse._defaults(this);
  }

  NotificationPreferenceResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _eventType = $v.eventType;
      _channel = $v.channel;
      _enabled = $v.enabled;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(NotificationPreferenceResponse other) {
    _$v = other as _$NotificationPreferenceResponse;
  }

  @override
  void update(void Function(NotificationPreferenceResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  NotificationPreferenceResponse build() => _build();

  _$NotificationPreferenceResponse _build() {
    final _$result = _$v ??
        _$NotificationPreferenceResponse._(
          eventType: BuiltValueNullFieldError.checkNotNull(
              eventType, r'NotificationPreferenceResponse', 'eventType'),
          channel: BuiltValueNullFieldError.checkNotNull(
              channel, r'NotificationPreferenceResponse', 'channel'),
          enabled: BuiltValueNullFieldError.checkNotNull(
              enabled, r'NotificationPreferenceResponse', 'enabled'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
