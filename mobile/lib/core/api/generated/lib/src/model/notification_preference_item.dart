//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/notification_channel.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'notification_preference_item.g.dart';

/// Одно изменение предпочтения доставки уведомлений.  Attributes:     event_type: Тип доменного события.     channel: Канал доставки (`push`/`email`/`telegram`).     enabled: Включает или отключает канал для события.  Notes:     Обязательные типы событий (счета, отмены занятий, безопасность)     отключить нельзя.  Examples:     >>> NotificationPreferenceItem(event_type=\"lesson.rescheduled\", channel=\"push\", enabled=False)
///
/// Properties:
/// * [eventType] 
/// * [channel] 
/// * [enabled] 
@BuiltValue()
abstract class NotificationPreferenceItem implements Built<NotificationPreferenceItem, NotificationPreferenceItemBuilder> {
  @BuiltValueField(wireName: r'event_type')
  String get eventType;

  @BuiltValueField(wireName: r'channel')
  NotificationChannel get channel;
  // enum channelEnum {  push,  email,  telegram,  };

  @BuiltValueField(wireName: r'enabled')
  bool get enabled;

  NotificationPreferenceItem._();

  factory NotificationPreferenceItem([void updates(NotificationPreferenceItemBuilder b)]) = _$NotificationPreferenceItem;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(NotificationPreferenceItemBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<NotificationPreferenceItem> get serializer => _$NotificationPreferenceItemSerializer();
}

class _$NotificationPreferenceItemSerializer implements PrimitiveSerializer<NotificationPreferenceItem> {
  @override
  final Iterable<Type> types = const [NotificationPreferenceItem, _$NotificationPreferenceItem];

  @override
  final String wireName = r'NotificationPreferenceItem';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    NotificationPreferenceItem object, {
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
    NotificationPreferenceItem object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required NotificationPreferenceItemBuilder result,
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
  NotificationPreferenceItem deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = NotificationPreferenceItemBuilder();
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

