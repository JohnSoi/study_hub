//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'submission_grade_request.g.dart';

/// Тело запроса оценивания сдачи задания.  Attributes:     score: Балл в диапазоне `0..max_score` задания.     feedback: Необязательная обратная связь преподавателя.  Notes:     Границы балла проверяются сервисом по `assignment.max_score`.  Examples:     >>> SubmissionGradeRequest(score=8, feedback=\"Хорошая работа\")
///
/// Properties:
/// * [score] 
/// * [feedback] 
@BuiltValue()
abstract class SubmissionGradeRequest implements Built<SubmissionGradeRequest, SubmissionGradeRequestBuilder> {
  @BuiltValueField(wireName: r'score')
  int get score;

  @BuiltValueField(wireName: r'feedback')
  String? get feedback;

  SubmissionGradeRequest._();

  factory SubmissionGradeRequest([void updates(SubmissionGradeRequestBuilder b)]) = _$SubmissionGradeRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SubmissionGradeRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SubmissionGradeRequest> get serializer => _$SubmissionGradeRequestSerializer();
}

class _$SubmissionGradeRequestSerializer implements PrimitiveSerializer<SubmissionGradeRequest> {
  @override
  final Iterable<Type> types = const [SubmissionGradeRequest, _$SubmissionGradeRequest];

  @override
  final String wireName = r'SubmissionGradeRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SubmissionGradeRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'score';
    yield serializers.serialize(
      object.score,
      specifiedType: const FullType(int),
    );
    if (object.feedback != null) {
      yield r'feedback';
      yield serializers.serialize(
        object.feedback,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    SubmissionGradeRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SubmissionGradeRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'score':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.score = valueDes;
          break;
        case r'feedback':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.feedback = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  SubmissionGradeRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SubmissionGradeRequestBuilder();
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

