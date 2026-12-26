//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/group_student_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'group_student_response.g.dart';

/// Представление записи студента в группе.  Attributes:     id: UUID записи `group_students`.     group_id: UUID группы.     student_id: UUID студента.     status: Статус записи (`active`/`transferred`/`completed`/`dropped`).     joined_at: Время зачисления (UTC).     left_at: Время выбытия/перевода (UTC).  Notes:     История записей сохраняется при переводе и исключении.  Examples:     >>> GroupStudentResponse.model_validate(enrollment)
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [studentId] 
/// * [status] 
/// * [joinedAt] 
/// * [leftAt] 
@BuiltValue()
abstract class GroupStudentResponse implements Built<GroupStudentResponse, GroupStudentResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'status')
  GroupStudentStatus get status;
  // enum statusEnum {  active,  transferred,  completed,  dropped,  };

  @BuiltValueField(wireName: r'joined_at')
  DateTime get joinedAt;

  @BuiltValueField(wireName: r'left_at')
  DateTime? get leftAt;

  GroupStudentResponse._();

  factory GroupStudentResponse([void updates(GroupStudentResponseBuilder b)]) = _$GroupStudentResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(GroupStudentResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<GroupStudentResponse> get serializer => _$GroupStudentResponseSerializer();
}

class _$GroupStudentResponseSerializer implements PrimitiveSerializer<GroupStudentResponse> {
  @override
  final Iterable<Type> types = const [GroupStudentResponse, _$GroupStudentResponse];

  @override
  final String wireName = r'GroupStudentResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    GroupStudentResponse object, {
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
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(GroupStudentStatus),
    );
    yield r'joined_at';
    yield serializers.serialize(
      object.joinedAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'left_at';
    yield object.leftAt == null ? null : serializers.serialize(
      object.leftAt,
      specifiedType: const FullType.nullable(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    GroupStudentResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required GroupStudentResponseBuilder result,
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
            specifiedType: const FullType(GroupStudentStatus),
          ) as GroupStudentStatus;
          result.status = valueDes;
          break;
        case r'joined_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.joinedAt = valueDes;
          break;
        case r'left_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.leftAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  GroupStudentResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = GroupStudentResponseBuilder();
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

