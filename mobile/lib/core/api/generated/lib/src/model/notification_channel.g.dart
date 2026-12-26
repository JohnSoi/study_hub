// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notification_channel.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const NotificationChannel _$push = const NotificationChannel._('push');
const NotificationChannel _$email = const NotificationChannel._('email');
const NotificationChannel _$telegram = const NotificationChannel._('telegram');

NotificationChannel _$valueOf(String name) {
  switch (name) {
    case 'push':
      return _$push;
    case 'email':
      return _$email;
    case 'telegram':
      return _$telegram;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<NotificationChannel> _$values =
    BuiltSet<NotificationChannel>(const <NotificationChannel>[
  _$push,
  _$email,
  _$telegram,
]);

class _$NotificationChannelMeta {
  const _$NotificationChannelMeta();
  NotificationChannel get push => _$push;
  NotificationChannel get email => _$email;
  NotificationChannel get telegram => _$telegram;
  NotificationChannel valueOf(String name) => _$valueOf(name);
  BuiltSet<NotificationChannel> get values => _$values;
}

mixin _$NotificationChannelMixin {
  // ignore: non_constant_identifier_names
  _$NotificationChannelMeta get NotificationChannel =>
      const _$NotificationChannelMeta();
}

Serializer<NotificationChannel> _$notificationChannelSerializer =
    _$NotificationChannelSerializer();

class _$NotificationChannelSerializer
    implements PrimitiveSerializer<NotificationChannel> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'push': 'push',
    'email': 'email',
    'telegram': 'telegram',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'push': 'push',
    'email': 'email',
    'telegram': 'telegram',
  };

  @override
  final Iterable<Type> types = const <Type>[NotificationChannel];
  @override
  final String wireName = 'NotificationChannel';

  @override
  Object serialize(Serializers serializers, NotificationChannel object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  NotificationChannel deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      NotificationChannel.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
