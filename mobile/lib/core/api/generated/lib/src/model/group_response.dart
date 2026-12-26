//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/group_status.dart';
import 'package:studyhub_api/src/model/group_teacher_response.dart';
import 'package:studyhub_api/src/model/date.dart';
import 'package:studyhub_api/src/model/group_schedule_slot_response.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'group_response.g.dart';

/// Представление группы с активными преподавателями и шаблоном расписания.  Attributes:     id: UUID группы.     course_id: UUID курса.     branch_id: UUID филиала.     title: Название группы.     status: Статус группы.     start_date: Дата старта группы.     end_date: Дата окончания группы.     capacity: Вместимость.     rate_coefficient: Коэффициент ставки преподавателя.     plan_version: Зафиксированная версия плана курса.     academic_head_id: UUID завуча группы.     is_public: Признак публичности набора.     cancellation_reason: Причина отмены группы.     created_at: Время создания записи (UTC).     updated_at: Время последнего изменения записи (UTC).     schedule_slots: Шаблон расписания группы.     teachers: Активные преподаватели группы.  Notes:     Возвращается эндпоинтами групп и операций управления группой.  Examples:     >>> GroupResponse(...)
///
/// Properties:
/// * [id] 
/// * [courseId] 
/// * [branchId] 
/// * [title] 
/// * [status] 
/// * [startDate] 
/// * [endDate] 
/// * [capacity] 
/// * [rateCoefficient] 
/// * [planVersion] 
/// * [academicHeadId] 
/// * [isPublic] 
/// * [cancellationReason] 
/// * [createdAt] 
/// * [updatedAt] 
/// * [scheduleSlots] 
/// * [teachers] 
@BuiltValue()
abstract class GroupResponse implements Built<GroupResponse, GroupResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'course_id')
  String get courseId;

  @BuiltValueField(wireName: r'branch_id')
  String get branchId;

  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'status')
  GroupStatus get status;
  // enum statusEnum {  draft,  recruiting,  active,  finished,  cancelled,  };

  @BuiltValueField(wireName: r'start_date')
  Date get startDate;

  @BuiltValueField(wireName: r'end_date')
  Date? get endDate;

  @BuiltValueField(wireName: r'capacity')
  int get capacity;

  @BuiltValueField(wireName: r'rate_coefficient')
  String get rateCoefficient;

  @BuiltValueField(wireName: r'plan_version')
  int? get planVersion;

  @BuiltValueField(wireName: r'academic_head_id')
  String? get academicHeadId;

  @BuiltValueField(wireName: r'is_public')
  bool get isPublic;

  @BuiltValueField(wireName: r'cancellation_reason')
  String? get cancellationReason;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  @BuiltValueField(wireName: r'schedule_slots')
  BuiltList<GroupScheduleSlotResponse> get scheduleSlots;

  @BuiltValueField(wireName: r'teachers')
  BuiltList<GroupTeacherResponse> get teachers;

  GroupResponse._();

  factory GroupResponse([void updates(GroupResponseBuilder b)]) = _$GroupResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(GroupResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<GroupResponse> get serializer => _$GroupResponseSerializer();
}

class _$GroupResponseSerializer implements PrimitiveSerializer<GroupResponse> {
  @override
  final Iterable<Type> types = const [GroupResponse, _$GroupResponse];

  @override
  final String wireName = r'GroupResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    GroupResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'course_id';
    yield serializers.serialize(
      object.courseId,
      specifiedType: const FullType(String),
    );
    yield r'branch_id';
    yield serializers.serialize(
      object.branchId,
      specifiedType: const FullType(String),
    );
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(GroupStatus),
    );
    yield r'start_date';
    yield serializers.serialize(
      object.startDate,
      specifiedType: const FullType(Date),
    );
    yield r'end_date';
    yield object.endDate == null ? null : serializers.serialize(
      object.endDate,
      specifiedType: const FullType.nullable(Date),
    );
    yield r'capacity';
    yield serializers.serialize(
      object.capacity,
      specifiedType: const FullType(int),
    );
    yield r'rate_coefficient';
    yield serializers.serialize(
      object.rateCoefficient,
      specifiedType: const FullType(String),
    );
    yield r'plan_version';
    yield object.planVersion == null ? null : serializers.serialize(
      object.planVersion,
      specifiedType: const FullType.nullable(int),
    );
    yield r'academic_head_id';
    yield object.academicHeadId == null ? null : serializers.serialize(
      object.academicHeadId,
      specifiedType: const FullType.nullable(String),
    );
    yield r'is_public';
    yield serializers.serialize(
      object.isPublic,
      specifiedType: const FullType(bool),
    );
    yield r'cancellation_reason';
    yield object.cancellationReason == null ? null : serializers.serialize(
      object.cancellationReason,
      specifiedType: const FullType.nullable(String),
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
    yield r'schedule_slots';
    yield serializers.serialize(
      object.scheduleSlots,
      specifiedType: const FullType(BuiltList, [FullType(GroupScheduleSlotResponse)]),
    );
    yield r'teachers';
    yield serializers.serialize(
      object.teachers,
      specifiedType: const FullType(BuiltList, [FullType(GroupTeacherResponse)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    GroupResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required GroupResponseBuilder result,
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
        case r'course_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.courseId = valueDes;
          break;
        case r'branch_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.branchId = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(GroupStatus),
          ) as GroupStatus;
          result.status = valueDes;
          break;
        case r'start_date':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(Date),
          ) as Date;
          result.startDate = valueDes;
          break;
        case r'end_date':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(Date),
          ) as Date?;
          if (valueDes == null) continue;
          result.endDate = valueDes;
          break;
        case r'capacity':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.capacity = valueDes;
          break;
        case r'rate_coefficient':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.rateCoefficient = valueDes;
          break;
        case r'plan_version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.planVersion = valueDes;
          break;
        case r'academic_head_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.academicHeadId = valueDes;
          break;
        case r'is_public':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.isPublic = valueDes;
          break;
        case r'cancellation_reason':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.cancellationReason = valueDes;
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
        case r'schedule_slots':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(GroupScheduleSlotResponse)]),
          ) as BuiltList<GroupScheduleSlotResponse>;
          result.scheduleSlots.replace(valueDes);
          break;
        case r'teachers':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(GroupTeacherResponse)]),
          ) as BuiltList<GroupTeacherResponse>;
          result.teachers.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  GroupResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = GroupResponseBuilder();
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

