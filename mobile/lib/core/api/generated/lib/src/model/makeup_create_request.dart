//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'makeup_create_request.g.dart';

/// Тело запроса записи на отработку пропущенного занятия.  Attributes:     attendance_id: UUID отметки пропущенного занятия (`absent` или `excused`).     target_lesson_id: UUID выбранного будущего занятия той же темы.  Notes:     Создавать запись может сам студент, родитель подопечного или завуч     группы пропущенного занятия; одна отметка допускает одну отработку.  Examples:     >>> MakeupCreateRequest(attendance_id=missed_attendance_id, target_lesson_id=target_lesson_id)
///
/// Properties:
/// * [attendanceId] 
/// * [targetLessonId] 
@BuiltValue()
abstract class MakeupCreateRequest implements Built<MakeupCreateRequest, MakeupCreateRequestBuilder> {
  @BuiltValueField(wireName: r'attendance_id')
  String get attendanceId;

  @BuiltValueField(wireName: r'target_lesson_id')
  String get targetLessonId;

  MakeupCreateRequest._();

  factory MakeupCreateRequest([void updates(MakeupCreateRequestBuilder b)]) = _$MakeupCreateRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(MakeupCreateRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<MakeupCreateRequest> get serializer => _$MakeupCreateRequestSerializer();
}

class _$MakeupCreateRequestSerializer implements PrimitiveSerializer<MakeupCreateRequest> {
  @override
  final Iterable<Type> types = const [MakeupCreateRequest, _$MakeupCreateRequest];

  @override
  final String wireName = r'MakeupCreateRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    MakeupCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'attendance_id';
    yield serializers.serialize(
      object.attendanceId,
      specifiedType: const FullType(String),
    );
    yield r'target_lesson_id';
    yield serializers.serialize(
      object.targetLessonId,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    MakeupCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required MakeupCreateRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'attendance_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.attendanceId = valueDes;
          break;
        case r'target_lesson_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.targetLessonId = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  MakeupCreateRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = MakeupCreateRequestBuilder();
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

