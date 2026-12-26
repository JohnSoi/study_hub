// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notification_response.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

class _$NotificationResponse extends NotificationResponse {
  @override
  final String id;
  @override
  final String eventType;
  @override
  final String title;
  @override
  final String body;
  @override
  final BuiltList<NotificationChannel> channels;
  @override
  final DateTime createdAt;
  @override
  final DateTime? processedAt;

  factory _$NotificationResponse(
          [void Function(NotificationResponseBuilder)? updates]) =>
      (NotificationResponseBuilder()..update(updates))._build();

  _$NotificationResponse._(
      {required this.id,
      required this.eventType,
      required this.title,
      required this.body,
      required this.channels,
      required this.createdAt,
      this.processedAt})
      : super._();
  @override
  NotificationResponse rebuild(
          void Function(NotificationResponseBuilder) updates) =>
      (toBuilder()..update(updates)).build();

  @override
  NotificationResponseBuilder toBuilder() =>
      NotificationResponseBuilder()..replace(this);

  @override
  bool operator ==(Object other) {
    if (identical(other, this)) return true;
    return other is NotificationResponse &&
        id == other.id &&
        eventType == other.eventType &&
        title == other.title &&
        body == other.body &&
        channels == other.channels &&
        createdAt == other.createdAt &&
        processedAt == other.processedAt;
  }

  @override
  int get hashCode {
    var _$hash = 0;
    _$hash = $jc(_$hash, id.hashCode);
    _$hash = $jc(_$hash, eventType.hashCode);
    _$hash = $jc(_$hash, title.hashCode);
    _$hash = $jc(_$hash, body.hashCode);
    _$hash = $jc(_$hash, channels.hashCode);
    _$hash = $jc(_$hash, createdAt.hashCode);
    _$hash = $jc(_$hash, processedAt.hashCode);
    _$hash = $jf(_$hash);
    return _$hash;
  }

  @override
  String toString() {
    return (newBuiltValueToStringHelper(r'NotificationResponse')
          ..add('id', id)
          ..add('eventType', eventType)
          ..add('title', title)
          ..add('body', body)
          ..add('channels', channels)
          ..add('createdAt', createdAt)
          ..add('processedAt', processedAt))
        .toString();
  }
}

class NotificationResponseBuilder
    implements Builder<NotificationResponse, NotificationResponseBuilder> {
  _$NotificationResponse? _$v;

  String? _id;
  String? get id => _$this._id;
  set id(String? id) => _$this._id = id;

  String? _eventType;
  String? get eventType => _$this._eventType;
  set eventType(String? eventType) => _$this._eventType = eventType;

  String? _title;
  String? get title => _$this._title;
  set title(String? title) => _$this._title = title;

  String? _body;
  String? get body => _$this._body;
  set body(String? body) => _$this._body = body;

  ListBuilder<NotificationChannel>? _channels;
  ListBuilder<NotificationChannel> get channels =>
      _$this._channels ??= ListBuilder<NotificationChannel>();
  set channels(ListBuilder<NotificationChannel>? channels) =>
      _$this._channels = channels;

  DateTime? _createdAt;
  DateTime? get createdAt => _$this._createdAt;
  set createdAt(DateTime? createdAt) => _$this._createdAt = createdAt;

  DateTime? _processedAt;
  DateTime? get processedAt => _$this._processedAt;
  set processedAt(DateTime? processedAt) => _$this._processedAt = processedAt;

  NotificationResponseBuilder() {
    NotificationResponse._defaults(this);
  }

  NotificationResponseBuilder get _$this {
    final $v = _$v;
    if ($v != null) {
      _id = $v.id;
      _eventType = $v.eventType;
      _title = $v.title;
      _body = $v.body;
      _channels = $v.channels.toBuilder();
      _createdAt = $v.createdAt;
      _processedAt = $v.processedAt;
      _$v = null;
    }
    return this;
  }

  @override
  void replace(NotificationResponse other) {
    _$v = other as _$NotificationResponse;
  }

  @override
  void update(void Function(NotificationResponseBuilder)? updates) {
    if (updates != null) updates(this);
  }

  @override
  NotificationResponse build() => _build();

  _$NotificationResponse _build() {
    _$NotificationResponse _$result;
    try {
      _$result = _$v ??
          _$NotificationResponse._(
            id: BuiltValueNullFieldError.checkNotNull(
                id, r'NotificationResponse', 'id'),
            eventType: BuiltValueNullFieldError.checkNotNull(
                eventType, r'NotificationResponse', 'eventType'),
            title: BuiltValueNullFieldError.checkNotNull(
                title, r'NotificationResponse', 'title'),
            body: BuiltValueNullFieldError.checkNotNull(
                body, r'NotificationResponse', 'body'),
            channels: channels.build(),
            createdAt: BuiltValueNullFieldError.checkNotNull(
                createdAt, r'NotificationResponse', 'createdAt'),
            processedAt: processedAt,
          );
    } catch (_) {
      late String _$failedField;
      try {
        _$failedField = 'channels';
        channels.build();
      } catch (e) {
        throw BuiltValueNestedFieldError(
            r'NotificationResponse', _$failedField, e.toString());
      }
      rethrow;
    }
    replace(_$result);
    return _$result;
  }
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
