//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'group_teacher_response.g.dart';

/// Представление назначения преподавателя на группу.  Attributes:     id: UUID записи `group_teachers`.     group_id: UUID группы.     teacher_id: UUID преподавателя.     is_primary: Признак основного преподавателя.     assigned_at: Время назначения (UTC).     unassigned_at: Время снятия с группы (UTC).  Notes:     Активные назначения имеют `unassigned_at = null`.  Examples:     >>> GroupTeacherResponse.model_validate(assignment)
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [teacherId] 
/// * [isPrimary] 
/// * [assignedAt] 
/// * [unassignedAt] 
@BuiltValue()
abstract class GroupTeacherResponse implements Built<GroupTeacherResponse, GroupTeacherResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'teacher_id')
  String get teacherId;

  @BuiltValueField(wireName: r'is_primary')
  bool get isPrimary;

  @BuiltValueField(wireName: r'assigned_at')
  DateTime get assignedAt;

  @BuiltValueField(wireName: r'unassigned_at')
  DateTime? get unassignedAt;

  GroupTeacherResponse._();

  factory GroupTeacherResponse([void updates(GroupTeacherResponseBuilder b)]) = _$GroupTeacherResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(GroupTeacherResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<GroupTeacherResponse> get serializer => _$GroupTeacherResponseSerializer();
}

class _$GroupTeacherResponseSerializer implements PrimitiveSerializer<GroupTeacherResponse> {
  @override
  final Iterable<Type> types = const [GroupTeacherResponse, _$GroupTeacherResponse];

  @override
  final String wireName = r'GroupTeacherResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    GroupTeacherResponse object, {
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
    yield r'teacher_id';
    yield serializers.serialize(
      object.teacherId,
      specifiedType: const FullType(String),
    );
    yield r'is_primary';
    yield serializers.serialize(
      object.isPrimary,
      specifiedType: const FullType(bool),
    );
    yield r'assigned_at';
    yield serializers.serialize(
      object.assignedAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'unassigned_at';
    yield object.unassignedAt == null ? null : serializers.serialize(
      object.unassignedAt,
      specifiedType: const FullType.nullable(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    GroupTeacherResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required GroupTeacherResponseBuilder result,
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
        case r'teacher_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.teacherId = valueDes;
          break;
        case r'is_primary':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.isPrimary = valueDes;
          break;
        case r'assigned_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.assignedAt = valueDes;
          break;
        case r'unassigned_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.unassignedAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  GroupTeacherResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = GroupTeacherResponseBuilder();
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

