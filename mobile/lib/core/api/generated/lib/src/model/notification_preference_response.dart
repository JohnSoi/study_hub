//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/notification_channel.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'notification_preference_response.g.dart';

/// Представление предпочтения пользователя по каналу и событию.  Attributes:     event_type: Тип доменного события.     channel: Канал доставки.     enabled: Признак включённости канала.  Notes:     Для обязательных событий и отсутствующих записей действует включённое     значение по умолчанию.  Examples:     >>> NotificationPreferenceResponse(     ...     event_type=\"lesson.rescheduled\",     ...     channel=\"push\",     ...     enabled=True,     ... )
///
/// Properties:
/// * [eventType] 
/// * [channel] 
/// * [enabled] 
@BuiltValue()
abstract class NotificationPreferenceResponse implements Built<NotificationPreferenceResponse, NotificationPreferenceResponseBuilder> {
  @BuiltValueField(wireName: r'event_type')
  String get eventType;

  @BuiltValueField(wireName: r'channel')
  NotificationChannel get channel;
  // enum channelEnum {  push,  email,  telegram,  };

  @BuiltValueField(wireName: r'enabled')
  bool get enabled;

  NotificationPreferenceResponse._();

  factory NotificationPreferenceResponse([void updates(NotificationPreferenceResponseBuilder b)]) = _$NotificationPreferenceResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(NotificationPreferenceResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<NotificationPreferenceResponse> get serializer => _$NotificationPreferenceResponseSerializer();
}

class _$NotificationPreferenceResponseSerializer implements PrimitiveSerializer<NotificationPreferenceResponse> {
  @override
  final Iterable<Type> types = const [NotificationPreferenceResponse, _$NotificationPreferenceResponse];

  @override
  final String wireName = r'NotificationPreferenceResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    NotificationPreferenceResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'event_type';
    yield serializers.serialize(
      object.eventType,
      specifiedType: const FullType(String),
    );
    yield r'channel';
    yield serializers.serialize(
      object.channel,
      specifiedType: const FullType(NotificationChannel),
    );
    yield r'enabled';
    yield serializers.serialize(
      object.enabled,
      specifiedType: const FullType(bool),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    NotificationPreferenceResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required NotificationPreferenceResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'event_type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.eventType = valueDes;
          break;
        case r'channel':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(NotificationChannel),
          ) as NotificationChannel;
          result.channel = valueDes;
          break;
        case r'enabled':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.enabled = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  NotificationPreferenceResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = NotificationPreferenceResponseBuilder();
    final serializedList = (serialized as Iterable<Object?>).toList();
    final unhandled = <Object?>[];
    _deserializeProperties(
      serializers,
      serialized,
      specifiedType: specifiedType,
      serializedList: serializedList,
      unhandled: unhandled,
      result: result,
    );
    return result.build();
  }
}

