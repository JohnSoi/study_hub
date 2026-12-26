//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/attendance_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'attendance_mark_input.g.dart';

/// Одна отметка посещаемости в массовом запросе.  Attributes:     student_id: UUID студента.     status: Статус посещаемости.     comment: Необязательный комментарий преподавателя.  Notes:     Студент должен быть активным участником занятия или записан на     отработку в это занятие.  Examples:     >>> AttendanceMarkInput(student_id=student_id, status=\"present\")
///
/// Properties:
/// * [studentId] 
/// * [status] 
/// * [comment] 
@BuiltValue()
abstract class AttendanceMarkInput implements Built<AttendanceMarkInput, AttendanceMarkInputBuilder> {
  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'status')
  AttendanceStatus get status;
  // enum statusEnum {  present,  late,  absent,  excused,  makeup_attended,  };

  @BuiltValueField(wireName: r'comment')
  String? get comment;

  AttendanceMarkInput._();

  factory AttendanceMarkInput([void updates(AttendanceMarkInputBuilder b)]) = _$AttendanceMarkInput;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AttendanceMarkInputBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AttendanceMarkInput> get serializer => _$AttendanceMarkInputSerializer();
}

class _$AttendanceMarkInputSerializer implements PrimitiveSerializer<AttendanceMarkInput> {
  @override
  final Iterable<Type> types = const [AttendanceMarkInput, _$AttendanceMarkInput];

  @override
  final String wireName = r'AttendanceMarkInput';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AttendanceMarkInput object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(AttendanceStatus),
    );
    if (object.comment != null) {
      yield r'comment';
      yield serializers.serialize(
        object.comment,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    AttendanceMarkInput object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AttendanceMarkInputBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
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
            specifiedType: const FullType(AttendanceStatus),
          ) as AttendanceStatus;
          result.status = valueDes;
          break;
        case r'comment':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.comment = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AttendanceMarkInput deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AttendanceMarkInputBuilder();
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

