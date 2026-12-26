// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notification_preference_item.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$NotificationPreferenceItem extends NotificationPreferenceItem {
  @override
  final String eventType;
  @override
  final NotificationChannel channel;
  @override
  final bool enabled;

  factory _$NotificationPreferenceItem(
          [void Function(NotificationPreferenceItemBuilder)? updates]) =>
      (NotificationPreferenceItemBuilder()..update(updates))._build();

  _$NotificationPreferenceItem._(
      {required this.eventType, required this.channel, required this.enabled})
      : super._();
  @override
  NotificationPreferenceItem rebuild(
          void Function(NotificationPreferenceItemBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  NotificationPreferenceItemBuilder toBuilder() =>
      NotificationPreferenceItemBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is NotificationPreferenceItem &&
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
    return (newBuiltValueToStringHelper(r'NotificationPreferenceItem')
          ..add('eventType', eventType)
          ..add('channel', channel)
          ..add('enabled', enabled))
        .toString();
  }
}

class NotificationPreferenceItemBuilder
    implements
        Builder<NotificationPreferenceItem, NotificationPreferenceItemBuilder> {
  _$NotificationPreferenceItem? _$v;

  String? _eventType;
  String? get eventType => _$this._eventType;
  set eventType(String? eventType) => _$this._eventType = eventType;

  NotificationChannel? _channel;
  NotificationChannel? get channel => _$this._channel;
  set channel(NotificationChannel? channel) => _$this._channel = channel;

  bool? _enabled;
  bool? get enabled => _$this._enabled;
  set enabled(bool? enabled) => _$this._enabled = enabled;

  NotificationPreferenceItemBuilder() {
    NotificationPreferenceItem._defaults(this);
  }

  NotificationPreferenceItemBuilder get _$this {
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
  void replace(NotificationPreferenceItem other) {
    _$v = other as _$NotificationPreferenceItem;
  }

  @override
  void update(void Function(NotificationPreferenceItemBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  NotificationPreferenceItem build() => _build();

  _$NotificationPreferenceItem _build() {
    final _$result = _$v ??
        _$NotificationPreferenceItem._(
          eventType: BuiltValueNullFieldError.checkNotNull(
              eventType, r'NotificationPreferenceItem', 'eventType'),
          channel: BuiltValueNullFieldError.checkNotNull(
              channel, r'NotificationPreferenceItem', 'channel'),
          enabled: BuiltValueNullFieldError.checkNotNull(
              enabled, r'NotificationPreferenceItem', 'enabled'),
        );
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
