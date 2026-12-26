//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'makeup_available_slot_response.g.dart';

/// Свободный слот занятия, доступный для отработки пропуска.  Attributes:     id: UUID целевого занятия.     group_id: UUID группы занятия.     group_title: Название группы.     course_id: UUID курса.     course_title: Название курса.     plan_item_id: UUID темы плана.     topic_title: Название темы занятия.     branch_id: UUID филиала.     branch_name: Название филиала.     starts_at: Время начала занятия (UTC).     ends_at: Время окончания занятия (UTC).     format: Формат занятия.     location: Аудитория или место проведения.     meeting_url: Ссылка на видеоконференцию.     free_places: Количество свободных мест с учётом активных студентов и отработок.  Notes:     Возвращаются только занятия той же темы, в будущем, в открытом     доступном филиале, без пересечений с занятиями и отработками студента.  Examples:     >>> MakeupAvailableSlotResponse(...)
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [groupTitle] 
/// * [courseId] 
/// * [courseTitle] 
/// * [planItemId] 
/// * [topicTitle] 
/// * [branchId] 
/// * [branchName] 
/// * [startsAt] 
/// * [endsAt] 
/// * [format] 
/// * [location] 
/// * [meetingUrl] 
/// * [freePlaces] 
@BuiltValue()
abstract class MakeupAvailableSlotResponse implements Built<MakeupAvailableSlotResponse, MakeupAvailableSlotResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'group_title')
  String get groupTitle;

  @BuiltValueField(wireName: r'course_id')
  String get courseId;

  @BuiltValueField(wireName: r'course_title')
  String get courseTitle;

  @BuiltValueField(wireName: r'plan_item_id')
  String get planItemId;

  @BuiltValueField(wireName: r'topic_title')
  String get topicTitle;

  @BuiltValueField(wireName: r'branch_id')
  String get branchId;

  @BuiltValueField(wireName: r'branch_name')
  String get branchName;

  @BuiltValueField(wireName: r'starts_at')
  DateTime get startsAt;

  @BuiltValueField(wireName: r'ends_at')
  DateTime get endsAt;

  @BuiltValueField(wireName: r'format')
  String get format;

  @BuiltValueField(wireName: r'location')
  String? get location;

  @BuiltValueField(wireName: r'meeting_url')
  String? get meetingUrl;

  @BuiltValueField(wireName: r'free_places')
  int get freePlaces;

  MakeupAvailableSlotResponse._();

  factory MakeupAvailableSlotResponse([void updates(MakeupAvailableSlotResponseBuilder b)]) = _$MakeupAvailableSlotResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(MakeupAvailableSlotResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<MakeupAvailableSlotResponse> get serializer => _$MakeupAvailableSlotResponseSerializer();
}

class _$MakeupAvailableSlotResponseSerializer implements PrimitiveSerializer<MakeupAvailableSlotResponse> {
  @override
  final Iterable<Type> types = const [MakeupAvailableSlotResponse, _$MakeupAvailableSlotResponse];

  @override
  final String wireName = r'MakeupAvailableSlotResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    MakeupAvailableSlotResponse object, {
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
    yield r'group_title';
    yield serializers.serialize(
      object.groupTitle,
      specifiedType: const FullType(String),
    );
    yield r'course_id';
    yield serializers.serialize(
      object.courseId,
      specifiedType: const FullType(String),
    );
    yield r'course_title';
    yield serializers.serialize(
      object.courseTitle,
      specifiedType: const FullType(String),
    );
    yield r'plan_item_id';
    yield serializers.serialize(
      object.planItemId,
      specifiedType: const FullType(String),
    );
    yield r'topic_title';
    yield serializers.serialize(
      object.topicTitle,
      specifiedType: const FullType(String),
    );
    yield r'branch_id';
    yield serializers.serialize(
      object.branchId,
      specifiedType: const FullType(String),
    );
    yield r'branch_name';
    yield serializers.serialize(
      object.branchName,
      specifiedType: const FullType(String),
    );
    yield r'starts_at';
    yield serializers.serialize(
      object.startsAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'ends_at';
    yield serializers.serialize(
      object.endsAt,
      specifiedType: const FullType(DateTime),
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
    yield r'free_places';
    yield serializers.serialize(
      object.freePlaces,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    MakeupAvailableSlotResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required MakeupAvailableSlotResponseBuilder result,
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
        case r'group_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.groupTitle = valueDes;
          break;
        case r'course_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.courseId = valueDes;
          break;
        case r'course_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.courseTitle = valueDes;
          break;
        case r'plan_item_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.planItemId = valueDes;
          break;
        case r'topic_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.topicTitle = valueDes;
          break;
        case r'branch_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.branchId = valueDes;
          break;
        case r'branch_name':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.branchName = valueDes;
          break;
        case r'starts_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.startsAt = valueDes;
          break;
        case r'ends_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.endsAt = valueDes;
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
        case r'free_places':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.freePlaces = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  MakeupAvailableSlotResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = MakeupAvailableSlotResponseBuilder();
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

