//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/makeup_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'makeup_response.g.dart';

/// Представление записи студента на отработку.  Attributes:     id: UUID записи на отработку.     missed_attendance_id: UUID отметки пропущенного занятия.     missed_lesson_id: UUID пропущенного занятия.     missed_group_id: UUID группы пропущенного занятия.     missed_group_title: Название группы пропущенного занятия.     missed_topic_title: Название темы пропущенного занятия.     target_lesson_id: UUID целевого занятия отработки.     target_group_id: UUID группы целевого занятия.     target_group_title: Название группы целевого занятия.     target_topic_title: Название темы отработки.     target_starts_at: Время начала целевого занятия (UTC).     target_ends_at: Время окончания целевого занятия (UTC).     student_id: UUID студента.     status: Статус записи на отработку.     created_at: Время создания записи (UTC).     updated_at: Время последнего изменения записи (UTC).     cancelled_at: Время отмены записи (UTC).  Notes:     Используется очередью завуча и личным кабинетом студента/родителя.  Examples:     >>> MakeupResponse(...)
///
/// Properties:
/// * [id] 
/// * [missedAttendanceId] 
/// * [missedLessonId] 
/// * [missedGroupId] 
/// * [missedGroupTitle] 
/// * [missedTopicTitle] 
/// * [targetLessonId] 
/// * [targetGroupId] 
/// * [targetGroupTitle] 
/// * [targetTopicTitle] 
/// * [targetStartsAt] 
/// * [targetEndsAt] 
/// * [studentId] 
/// * [status] 
/// * [createdAt] 
/// * [updatedAt] 
/// * [cancelledAt] 
@BuiltValue()
abstract class MakeupResponse implements Built<MakeupResponse, MakeupResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'missed_attendance_id')
  String get missedAttendanceId;

  @BuiltValueField(wireName: r'missed_lesson_id')
  String get missedLessonId;

  @BuiltValueField(wireName: r'missed_group_id')
  String get missedGroupId;

  @BuiltValueField(wireName: r'missed_group_title')
  String get missedGroupTitle;

  @BuiltValueField(wireName: r'missed_topic_title')
  String get missedTopicTitle;

  @BuiltValueField(wireName: r'target_lesson_id')
  String get targetLessonId;

  @BuiltValueField(wireName: r'target_group_id')
  String get targetGroupId;

  @BuiltValueField(wireName: r'target_group_title')
  String get targetGroupTitle;

  @BuiltValueField(wireName: r'target_topic_title')
  String get targetTopicTitle;

  @BuiltValueField(wireName: r'target_starts_at')
  DateTime get targetStartsAt;

  @BuiltValueField(wireName: r'target_ends_at')
  DateTime get targetEndsAt;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'status')
  MakeupStatus get status;
  // enum statusEnum {  booked,  attended,  missed,  cancelled,  };

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  @BuiltValueField(wireName: r'cancelled_at')
  DateTime? get cancelledAt;

  MakeupResponse._();

  factory MakeupResponse([void updates(MakeupResponseBuilder b)]) = _$MakeupResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(MakeupResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<MakeupResponse> get serializer => _$MakeupResponseSerializer();
}

class _$MakeupResponseSerializer implements PrimitiveSerializer<MakeupResponse> {
  @override
  final Iterable<Type> types = const [MakeupResponse, _$MakeupResponse];

  @override
  final String wireName = r'MakeupResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    MakeupResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'missed_attendance_id';
    yield serializers.serialize(
      object.missedAttendanceId,
      specifiedType: const FullType(String),
    );
    yield r'missed_lesson_id';
    yield serializers.serialize(
      object.missedLessonId,
      specifiedType: const FullType(String),
    );
    yield r'missed_group_id';
    yield serializers.serialize(
      object.missedGroupId,
      specifiedType: const FullType(String),
    );
    yield r'missed_group_title';
    yield serializers.serialize(
      object.missedGroupTitle,
      specifiedType: const FullType(String),
    );
    yield r'missed_topic_title';
    yield serializers.serialize(
      object.missedTopicTitle,
      specifiedType: const FullType(String),
    );
    yield r'target_lesson_id';
    yield serializers.serialize(
      object.targetLessonId,
      specifiedType: const FullType(String),
    );
    yield r'target_group_id';
    yield serializers.serialize(
      object.targetGroupId,
      specifiedType: const FullType(String),
    );
    yield r'target_group_title';
    yield serializers.serialize(
      object.targetGroupTitle,
      specifiedType: const FullType(String),
    );
    yield r'target_topic_title';
    yield serializers.serialize(
      object.targetTopicTitle,
      specifiedType: const FullType(String),
    );
    yield r'target_starts_at';
    yield serializers.serialize(
      object.targetStartsAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'target_ends_at';
    yield serializers.serialize(
      object.targetEndsAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(MakeupStatus),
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
    yield r'cancelled_at';
    yield object.cancelledAt == null ? null : serializers.serialize(
      object.cancelledAt,
      specifiedType: const FullType.nullable(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    MakeupResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required MakeupResponseBuilder result,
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
        case r'missed_attendance_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.missedAttendanceId = valueDes;
          break;
        case r'missed_lesson_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.missedLessonId = valueDes;
          break;
        case r'missed_group_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.missedGroupId = valueDes;
          break;
        case r'missed_group_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.missedGroupTitle = valueDes;
          break;
        case r'missed_topic_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.missedTopicTitle = valueDes;
          break;
        case r'target_lesson_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.targetLessonId = valueDes;
          break;
        case r'target_group_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.targetGroupId = valueDes;
          break;
        case r'target_group_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.targetGroupTitle = valueDes;
          break;
        case r'target_topic_title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.targetTopicTitle = valueDes;
          break;
        case r'target_starts_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.targetStartsAt = valueDes;
          break;
        case r'target_ends_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.targetEndsAt = valueDes;
          break;
        case r'student_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentId = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(MakeupStatus),
          ) as MakeupStatus;
          result.status = valueDes;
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
        case r'cancelled_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.cancelledAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  MakeupResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = MakeupResponseBuilder();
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

