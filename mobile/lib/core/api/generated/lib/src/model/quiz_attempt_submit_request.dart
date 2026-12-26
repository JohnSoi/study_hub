//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_attempt_submit_request.g.dart';

/// Тело запроса отправки ответов попытки теста.  Attributes:     answers: Ответы студента, где ключ — строковый UUID вопроса.  Notes:     Проверка ответов выполняется автоматически на сервере; правильные     ответы студенту не раскрываются.  Examples:     >>> QuizAttemptSubmitRequest(answers={\"<question_id>\": \"Париж\"})
///
/// Properties:
/// * [answers] 
@BuiltValue()
abstract class QuizAttemptSubmitRequest implements Built<QuizAttemptSubmitRequest, QuizAttemptSubmitRequestBuilder> {
  @BuiltValueField(wireName: r'answers')
  JsonObject? get answers;

  QuizAttemptSubmitRequest._();

  factory QuizAttemptSubmitRequest([void updates(QuizAttemptSubmitRequestBuilder b)]) = _$QuizAttemptSubmitRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(QuizAttemptSubmitRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<QuizAttemptSubmitRequest> get serializer => _$QuizAttemptSubmitRequestSerializer();
}

class _$QuizAttemptSubmitRequestSerializer implements PrimitiveSerializer<QuizAttemptSubmitRequest> {
  @override
  final Iterable<Type> types = const [QuizAttemptSubmitRequest, _$QuizAttemptSubmitRequest];

  @override
  final String wireName = r'QuizAttemptSubmitRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    QuizAttemptSubmitRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    if (object.answers != null) {
      yield r'answers';
      yield serializers.serialize(
        object.answers,
        specifiedType: const FullType(JsonObject),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    QuizAttemptSubmitRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required QuizAttemptSubmitRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'answers':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(JsonObject),
          ) as JsonObject;
          result.answers = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  QuizAttemptSubmitRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = QuizAttemptSubmitRequestBuilder();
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

