//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/lesson_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'lesson_response.g.dart';

/// Представление занятия группы.  Attributes:     id: UUID занятия.     group_id: UUID группы.     plan_item_id: UUID темы учебного плана.     plan_item_title: Название темы плана.     plan_item_position: Позиция темы в плане.     teacher_id: UUID преподавателя занятия.     starts_at: Время начала занятия (UTC).     ends_at: Время окончания занятия (UTC).     status: Статус занятия.     format: Формат занятия (`offline`/`online`).     location: Аудитория или место проведения.     meeting_url: Ссылка на видеоконференцию.     meeting_link_published_at: Время публикации ссылки (UTC).     cancellation_reason: Причина отмены занятия.     is_rescheduled: Признак того, что занятие переносилось.     created_at: Время создания записи (UTC).     updated_at: Время последнего изменения записи (UTC).  Notes:     Ответ объединяет поля `lessons` с названием/позицией темы и признаком     переноса из истории `lesson_reschedules`.  Examples:     >>> LessonResponse(...)
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [planItemId] 
/// * [planItemTitle] 
/// * [planItemPosition] 
/// * [teacherId] 
/// * [startsAt] 
/// * [endsAt] 
/// * [status] 
/// * [format] 
/// * [location] 
/// * [meetingUrl] 
/// * [meetingLinkPublishedAt] 
/// * [cancellationReason] 
/// * [isRescheduled] 
/// * [createdAt] 
/// * [updatedAt] 
@BuiltValue()
abstract class LessonResponse implements Built<LessonResponse, LessonResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'plan_item_id')
  String get planItemId;

  @BuiltValueField(wireName: r'plan_item_title')
  String get planItemTitle;

  @BuiltValueField(wireName: r'plan_item_position')
  int get planItemPosition;

  @BuiltValueField(wireName: r'teacher_id')
  String? get teacherId;

  @BuiltValueField(wireName: r'starts_at')
  DateTime get startsAt;

  @BuiltValueField(wireName: r'ends_at')
  DateTime get endsAt;

  @BuiltValueField(wireName: r'status')
  LessonStatus get status;
  // enum statusEnum {  planned,  held,  cancelled_by_school,  cancelled_by_teacher,  };

  @BuiltValueField(wireName: r'format')
  String get format;

  @BuiltValueField(wireName: r'location')
  String? get location;

  @BuiltValueField(wireName: r'meeting_url')
  String? get meetingUrl;

  @BuiltValueField(wireName: r'meeting_link_published_at')
  DateTime? get meetingLinkPublishedAt;

  @BuiltValueField(wireName: r'cancellation_reason')
  String? get cancellationReason;

  @BuiltValueField(wireName: r'is_rescheduled')
  bool get isRescheduled;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  LessonResponse._();

  factory LessonResponse([void updates(LessonResponseBuilder b)]) = _$LessonResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(LessonResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<LessonResponse> get serializer => _$LessonResponseSerializer();
}

class _$LessonResponseSerializer implements PrimitiveSerializer<LessonResponse> {
  @override
  final Iterable<Type> types = const [LessonResponse, _$LessonResponse];

  @override
  final String wireName = r'LessonResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    LessonResponse object, {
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
    yield r'plan_item_id';
    yield serializers.serialize(
      object.planItemId,
      specifiedType: const FullType(String),
    );
    yield r'plan_item_title';
    yield serializers.serialize(
      object.planItemTitle,
      specifiedType: const FullType(String),
    );
    yield r'plan_item_position';
    yield serializers.serialize(
      object.planItemPosition,
      specifiedType: const FullType(int),
    );
    yield r'teacher_id';
    yield object.teacherId == null ? null : serializers.serialize(
      object.teacherId,
      specifiedType: const FullType.nullable(String),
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
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(LessonStatus),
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
    yield r'meeting_link_published_at';
    yield object.meetingLinkPublishedAt == null ? null : serializers.serialize(
      object.meetingLinkPublishedAt,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'cancellation_reason';
    yield object.cancellationReason == null ? null : serializers.serialize(
      object.cancellationReason,
      specifiedType: const FullType.nullable(String),
    );
    yield r'is_rescheduled';
    yield serializers.serialize(
      object.isRescheduled,
      specifiedType: const FullType(bool),
    );
    yield r'created_at';
    yield serializers.serialize(
      object.createdAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'updated_at';
    yield serializers.serialize(
      object.updatedAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    LessonResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required LessonResponseBuilder result,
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
        case r'plan_item_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.planItemId = valueDes;
          break;
        case r'plan_item_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.planItemTitle = valueDes;
          break;
        case r'plan_item_position':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.planItemPosition = valueDes;
          break;
        case r'teacher_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.teacherId = valueDes;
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
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(LessonStatus),
          ) as LessonStatus;
          result.status = valueDes;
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
        case r'meeting_link_published_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.meetingLinkPublishedAt = valueDes;
          break;
        case r'cancellation_reason':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.cancellationReason = valueDes;
          break;
        case r'is_rescheduled':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.isRescheduled = valueDes;
          break;
        case r'created_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.createdAt = valueDes;
          break;
        case r'updated_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.updatedAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  LessonResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = LessonResponseBuilder();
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

