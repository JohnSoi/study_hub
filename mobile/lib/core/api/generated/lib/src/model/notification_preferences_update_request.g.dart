// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notification_preferences_update_request.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$NotificationPreferencesUpdateRequest
    extends NotificationPreferencesUpdateRequest {
  @override
  final BuiltList<NotificationPreferenceItem>? items;
  @override
  final String? eventType;
  @override
  final NotificationChannel? channel;
  @override
  final bool? enabled;

  factory _$NotificationPreferencesUpdateRequest(
          [void Function(NotificationPreferencesUpdateRequestBuilder)?
              updates]) =>
      (NotificationPreferencesUpdateRequestBuilder()..update(updates))._build();

  _$NotificationPreferencesUpdateRequest._(
      {this.items, this.eventType, this.channel, this.enabled})
      : super._();
  @override
  NotificationPreferencesUpdateRequest rebuild(
          void Function(NotificationPreferencesUpdateRequestBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  NotificationPreferencesUpdateRequestBuilder toBuilder() =>
      NotificationPreferencesUpdateRequestBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is NotificationPreferencesUpdateRequest &&
        items == other.items &&
        eventType == other.eventType &&
        channel == other.channel &&
        enabled == other.enabled;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, items.hashCode);
    _$hash = $jc(_$hash, eventType.hashCode);
    _$hash = $jc(_$hash, channel.hashCode);
    _$hash = $jc(_$hash, enabled.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'NotificationPreferencesUpdateRequest')
          ..add('items', items)
          ..add('eventType', eventType)
          ..add('channel', channel)
          ..add('enabled', enabled))
        .toString();
  }
}

class NotificationPreferencesUpdateRequestBuilder
    implements
        Builder<NotificationPreferencesUpdateRequest,
            NotificationPreferencesUpdateRequestBuilder> {
  _$NotificationPreferencesUpdateRequest? _$v;

  ListBuilder<NotificationPreferenceItem>? _items;
  ListBuilder<NotificationPreferenceItem> get items =>
      _$this._items ??= ListBuilder<NotificationPreferenceItem>();
  set items(ListBuilder<NotificationPreferenceItem>? items) =>
      _$this._items = items;

  String? _eventType;
  String? get eventType => _$this._eventType;
  set eventType(String? eventType) => _$this._eventType = eventType;

  NotificationChannel? _channel;
  NotificationChannel? get channel => _$this._channel;
  set channel(NotificationChannel? channel) => _$this._channel = channel;

  bool? _enabled;
  bool? get enabled => _$this._enabled;
  set enabled(bool? enabled) => _$this._enabled = enabled;

  NotificationPreferencesUpdateRequestBuilder() {
    NotificationPreferencesUpdateRequest._defaults(this);
  }

  NotificationPreferencesUpdateRequestBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _items = $v.items?.toBuilder();
      _eventType = $v.eventType;
      _channel = $v.channel;
      _enabled = $v.enabled;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(NotificationPreferencesUpdateRequest other) {
    _$v = other as _$NotificationPreferencesUpdateRequest;
  }

  @override
  void update(
      void Function(NotificationPreferencesUpdateRequestBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  NotificationPreferencesUpdateRequest build() => _build();

  _$NotificationPreferencesUpdateRequest _build() {
    _$NotificationPreferencesUpdateRequest _$result;
    try {
      _$result = _$v ??
          _$NotificationPreferencesUpdateRequest._(
            items: _items?.build(),
            eventType: eventType,
            channel: channel,
            enabled: enabled,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'items';
        _items?.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'NotificationPreferencesUpdateRequest',
            _$failedField,
            e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
