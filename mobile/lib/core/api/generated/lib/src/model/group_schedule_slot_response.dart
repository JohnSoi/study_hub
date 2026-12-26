//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'group_schedule_slot_response.g.dart';

/// Представление слота шаблона расписания группы.  Attributes:     id: UUID слота.     group_id: UUID группы.     weekday: День недели (1–7).     starts_local_time: Время начала в формате HH:MM.     duration_minutes: Длительность занятия в минутах.     format: Формат занятия.     location: Аудитория или место проведения.     meeting_url: Ссылка на видеоконференцию.  Notes:     Входит в детальное представление группы.  Examples:     >>> GroupScheduleSlotResponse(...)
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [weekday] 
/// * [startsLocalTime] 
/// * [durationMinutes] 
/// * [format] 
/// * [location] 
/// * [meetingUrl] 
@BuiltValue()
abstract class GroupScheduleSlotResponse implements Built<GroupScheduleSlotResponse, GroupScheduleSlotResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'weekday')
  int get weekday;

  @BuiltValueField(wireName: r'starts_local_time')
  String get startsLocalTime;

  @BuiltValueField(wireName: r'duration_minutes')
  int get durationMinutes;

  @BuiltValueField(wireName: r'format')
  String get format;

  @BuiltValueField(wireName: r'location')
  String? get location;

  @BuiltValueField(wireName: r'meeting_url')
  String? get meetingUrl;

  GroupScheduleSlotResponse._();

  factory GroupScheduleSlotResponse([void updates(GroupScheduleSlotResponseBuilder b)]) = _$GroupScheduleSlotResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(GroupScheduleSlotResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<GroupScheduleSlotResponse> get serializer => _$GroupScheduleSlotResponseSerializer();
}

class _$GroupScheduleSlotResponseSerializer implements PrimitiveSerializer<GroupScheduleSlotResponse> {
  @override
  final Iterable<Type> types = const [GroupScheduleSlotResponse, _$GroupScheduleSlotResponse];

  @override
  final String wireName = r'GroupScheduleSlotResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    GroupScheduleSlotResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'group_id';
    yield serializers.serialize(
      object.groupId,
      specifiedType: const FullType(String),
    );
    yield r'weekday';
    yield serializers.serialize(
      object.weekday,
      specifiedType: const FullType(int),
    );
    yield r'starts_local_time';
    yield serializers.serialize(
      object.startsLocalTime,
      specifiedType: const FullType(String),
    );
    yield r'duration_minutes';
    yield serializers.serialize(
      object.durationMinutes,
      specifiedType: const FullType(int),
    );
    yield r'format';
    yield serializers.serialize(
      object.format,
      specifiedType: const FullType(String),
    );
    yield r'location';
    yield object.location == null ? null : serializers.serialize(
      object.location,
      specifiedType: const FullType.nullable(String),
    );
    yield r'meeting_url';
    yield object.meetingUrl == null ? null : serializers.serialize(
      object.meetingUrl,
      specifiedType: const FullType.nullable(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    GroupScheduleSlotResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required GroupScheduleSlotResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.id = valueDes;
          break;
        case r'group_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.groupId = valueDes;
          break;
        case r'weekday':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.weekday = valueDes;
          break;
        case r'starts_local_time':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.startsLocalTime = valueDes;
          break;
        case r'duration_minutes':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.durationMinutes = valueDes;
          break;
        case r'format':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.format = valueDes;
          break;
        case r'location':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.location = valueDes;
          break;
        case r'meeting_url':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.meetingUrl = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  GroupScheduleSlotResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = GroupScheduleSlotResponseBuilder();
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

