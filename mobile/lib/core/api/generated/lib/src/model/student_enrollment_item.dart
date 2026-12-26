//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/group_student_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'student_enrollment_item.g.dart';

/// Запись студента в группу в истории переводов.  Attributes:     group_id: UUID группы.     group_title: Название группы.     course_id: UUID курса группы.     status: Статус записи студента.     joined_at: Время зачисления (UTC).     left_at: Время выбытия (UTC) или `null`.  Notes:     История включает все записи студента, включая переведённые и исключённые.  Examples:     >>> StudentEnrollmentItem(...)
///
/// Properties:
/// * [groupId] 
/// * [groupTitle] 
/// * [courseId] 
/// * [status] 
/// * [joinedAt] 
/// * [leftAt] 
@BuiltValue()
abstract class StudentEnrollmentItem implements Built<StudentEnrollmentItem, StudentEnrollmentItemBuilder> {
  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'group_title')
  String get groupTitle;

  @BuiltValueField(wireName: r'course_id')
  String get courseId;

  @BuiltValueField(wireName: r'status')
  GroupStudentStatus get status;
  // enum statusEnum {  active,  transferred,  completed,  dropped,  };

  @BuiltValueField(wireName: r'joined_at')
  DateTime get joinedAt;

  @BuiltValueField(wireName: r'left_at')
  DateTime? get leftAt;

  StudentEnrollmentItem._();

  factory StudentEnrollmentItem([void updates(StudentEnrollmentItemBuilder b)]) = _$StudentEnrollmentItem;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(StudentEnrollmentItemBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<StudentEnrollmentItem> get serializer => _$StudentEnrollmentItemSerializer();
}

class _$StudentEnrollmentItemSerializer implements PrimitiveSerializer<StudentEnrollmentItem> {
  @override
  final Iterable<Type> types = const [StudentEnrollmentItem, _$StudentEnrollmentItem];

  @override
  final String wireName = r'StudentEnrollmentItem';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    StudentEnrollmentItem object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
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
    StudentEnrollmentItem object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required StudentEnrollmentItemBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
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
  StudentEnrollmentItem deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = StudentEnrollmentItemBuilder();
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

