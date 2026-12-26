//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/notification_preference_item.dart';
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/notification_channel.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'notification_preferences_update_request.g.dart';

/// Тело запроса изменения предпочтений уведомлений.  Attributes:     items: Список изменяемых предпочтений.     event_type: Тип события для одиночного изменения.     channel: Канал для одиночного изменения.     enabled: Новое состояние для одиночного изменения.  Notes:     Допускается либо список `items`, либо одиночная тройка     `event_type`/`channel`/`enabled`.  Examples:     >>> NotificationPreferencesUpdateRequest(     ...     items=[     ...         NotificationPreferenceItem(event_type=\"lesson.rescheduled\", channel=\"push\", enabled=False)     ...     ]     ... )
///
/// Properties:
/// * [items] 
/// * [eventType] 
/// * [channel] 
/// * [enabled] 
@BuiltValue()
abstract class NotificationPreferencesUpdateRequest implements Built<NotificationPreferencesUpdateRequest, NotificationPreferencesUpdateRequestBuilder> {
  @BuiltValueField(wireName: r'items')
  BuiltList<NotificationPreferenceItem>? get items;

  @BuiltValueField(wireName: r'event_type')
  String? get eventType;

  @BuiltValueField(wireName: r'channel')
  NotificationChannel? get channel;
  // enum channelEnum {  push,  email,  telegram,  };

  @BuiltValueField(wireName: r'enabled')
  bool? get enabled;

  NotificationPreferencesUpdateRequest._();

  factory NotificationPreferencesUpdateRequest([void updates(NotificationPreferencesUpdateRequestBuilder b)]) = _$NotificationPreferencesUpdateRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(NotificationPreferencesUpdateRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<NotificationPreferencesUpdateRequest> get serializer => _$NotificationPreferencesUpdateRequestSerializer();
}

class _$NotificationPreferencesUpdateRequestSerializer implements PrimitiveSerializer<NotificationPreferencesUpdateRequest> {
  @override
  final Iterable<Type> types = const [NotificationPreferencesUpdateRequest, _$NotificationPreferencesUpdateRequest];

  @override
  final String wireName = r'NotificationPreferencesUpdateRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    NotificationPreferencesUpdateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    if (object.items != null) {
      yield r'items';
      yield serializers.serialize(
        object.items,
        specifiedType: const FullType.nullable(BuiltList, [FullType(NotificationPreferenceItem)]),
      );
    }
    if (object.eventType != null) {
      yield r'event_type';
      yield serializers.serialize(
        object.eventType,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.channel != null) {
      yield r'channel';
      yield serializers.serialize(
        object.channel,
        specifiedType: const FullType.nullable(NotificationChannel),
      );
    }
    if (object.enabled != null) {
      yield r'enabled';
      yield serializers.serialize(
        object.enabled,
        specifiedType: const FullType.nullable(bool),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    NotificationPreferencesUpdateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required NotificationPreferencesUpdateRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'items':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(BuiltList, [FullType(NotificationPreferenceItem)]),
          ) as BuiltList<NotificationPreferenceItem>?;
          if (valueDes == null) continue;
          result.items.replace(valueDes);
          break;
        case r'event_type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.eventType = valueDes;
          break;
        case r'channel':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(NotificationChannel),
          ) as NotificationChannel?;
          if (valueDes == null) continue;
          result.channel = valueDes;
          break;
        case r'enabled':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(bool),
          ) as bool?;
          if (valueDes == null) continue;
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
  NotificationPreferencesUpdateRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = NotificationPreferencesUpdateRequestBuilder();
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

