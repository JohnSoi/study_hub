//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/attendance_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'attendance_response.g.dart';

/// Представление отметки посещаемости студента.  Attributes:     id: UUID отметки.     lesson_id: UUID занятия.     student_id: UUID студента.     status: Статус посещаемости.     comment: Комментарий к отметке.     marked_by: UUID пользователя, выставившего отметку.     marked_at: Время последнего выставления отметки (UTC).     charged: Признак списания занятия с абонемента.  Notes:     Флаг `charged` заполняется интеграцией с абонементами (этап 9);     отметки отработок (`makeup_attended`) не списывают абонемент.  Examples:     >>> AttendanceResponse.model_validate(attendance)
///
/// Properties:
/// * [id] 
/// * [lessonId] 
/// * [studentId] 
/// * [status] 
/// * [comment] 
/// * [markedBy] 
/// * [markedAt] 
/// * [charged] 
@BuiltValue()
abstract class AttendanceResponse implements Built<AttendanceResponse, AttendanceResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'lesson_id')
  String get lessonId;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'status')
  AttendanceStatus get status;
  // enum statusEnum {  present,  late,  absent,  excused,  makeup_attended,  };

  @BuiltValueField(wireName: r'comment')
  String? get comment;

  @BuiltValueField(wireName: r'marked_by')
  String? get markedBy;

  @BuiltValueField(wireName: r'marked_at')
  DateTime get markedAt;

  @BuiltValueField(wireName: r'charged')
  bool get charged;

  AttendanceResponse._();

  factory AttendanceResponse([void updates(AttendanceResponseBuilder b)]) = _$AttendanceResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AttendanceResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AttendanceResponse> get serializer => _$AttendanceResponseSerializer();
}

class _$AttendanceResponseSerializer implements PrimitiveSerializer<AttendanceResponse> {
  @override
  final Iterable<Type> types = const [AttendanceResponse, _$AttendanceResponse];

  @override
  final String wireName = r'AttendanceResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AttendanceResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'lesson_id';
    yield serializers.serialize(
      object.lessonId,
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
      specifiedType: const FullType(AttendanceStatus),
    );
    yield r'comment';
    yield object.comment == null ? null : serializers.serialize(
      object.comment,
      specifiedType: const FullType.nullable(String),
    );
    yield r'marked_by';
    yield object.markedBy == null ? null : serializers.serialize(
      object.markedBy,
      specifiedType: const FullType.nullable(String),
    );
    yield r'marked_at';
    yield serializers.serialize(
      object.markedAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'charged';
    yield serializers.serialize(
      object.charged,
      specifiedType: const FullType(bool),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    AttendanceResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AttendanceResponseBuilder result,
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
        case r'lesson_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.lessonId = valueDes;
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
        case r'marked_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.markedBy = valueDes;
          break;
        case r'marked_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.markedAt = valueDes;
          break;
        case r'charged':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.charged = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AttendanceResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AttendanceResponseBuilder();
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

