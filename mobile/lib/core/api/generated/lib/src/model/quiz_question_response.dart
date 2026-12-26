//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/question_type.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_question_response.g.dart';

/// Представление вопроса теста для сотрудника (с правильным ответом).  Attributes:     id: UUID вопроса.     quiz_id: UUID теста.     type: Тип вопроса.     text: Текст вопроса.     options: Варианты ответа или `null`.     correct_answer: Правильный ответ.     points: Количество баллов за вопрос.     position: Позиция вопроса в тесте.     created_at: Время создания записи (UTC).     updated_at: Время последнего изменения записи (UTC).  Notes:     Содержит `correct_answer`; никогда не отдаётся студентам.  Examples:     >>> QuizQuestionResponse.model_validate(question)
///
/// Properties:
/// * [id] 
/// * [quizId] 
/// * [type] 
/// * [text] 
/// * [options] 
/// * [correctAnswer] 
/// * [points] 
/// * [position] 
/// * [createdAt] 
/// * [updatedAt] 
@BuiltValue()
abstract class QuizQuestionResponse implements Built<QuizQuestionResponse, QuizQuestionResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'quiz_id')
  String get quizId;

  @BuiltValueField(wireName: r'type')
  QuestionType get type;
  // enum typeEnum {  single_choice,  multiple_choice,  short_text,  };

  @BuiltValueField(wireName: r'text')
  String get text;

  @BuiltValueField(wireName: r'options')
  BuiltList<String>? get options;

  @BuiltValueField(wireName: r'correct_answer')
  JsonObject? get correctAnswer;

  @BuiltValueField(wireName: r'points')
  int get points;

  @BuiltValueField(wireName: r'position')
  int get position;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  QuizQuestionResponse._();

  factory QuizQuestionResponse([void updates(QuizQuestionResponseBuilder b)]) = _$QuizQuestionResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(QuizQuestionResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<QuizQuestionResponse> get serializer => _$QuizQuestionResponseSerializer();
}

class _$QuizQuestionResponseSerializer implements PrimitiveSerializer<QuizQuestionResponse> {
  @override
  final Iterable<Type> types = const [QuizQuestionResponse, _$QuizQuestionResponse];

  @override
  final String wireName = r'QuizQuestionResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    QuizQuestionResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'quiz_id';
    yield serializers.serialize(
      object.quizId,
      specifiedType: const FullType(String),
    );
    yield r'type';
    yield serializers.serialize(
      object.type,
      specifiedType: const FullType(QuestionType),
    );
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
    yield r'options';
    yield object.options == null ? null : serializers.serialize(
      object.options,
      specifiedType: const FullType.nullable(BuiltList, [FullType(String)]),
    );
    yield r'correct_answer';
    yield object.correctAnswer == null ? null : serializers.serialize(
      object.correctAnswer,
      specifiedType: const FullType.nullable(JsonObject),
    );
    yield r'points';
    yield serializers.serialize(
      object.points,
      specifiedType: const FullType(int),
    );
    yield r'position';
    yield serializers.serialize(
      object.position,
      specifiedType: const FullType(int),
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
  }

  @override
  Object serialize(
    Serializers serializers,
    QuizQuestionResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required QuizQuestionResponseBuilder result,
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
        case r'quiz_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.quizId = valueDes;
          break;
        case r'type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(QuestionType),
          ) as QuestionType;
          result.type = valueDes;
          break;
        case r'text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.text = valueDes;
          break;
        case r'options':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(BuiltList, [FullType(String)]),
          ) as BuiltList<String>?;
          if (valueDes == null) continue;
          result.options.replace(valueDes);
          break;
        case r'correct_answer':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(JsonObject),
          ) as JsonObject?;
          if (valueDes == null) continue;
          result.correctAnswer = valueDes;
          break;
        case r'points':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.points = valueDes;
          break;
        case r'position':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.position = valueDes;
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
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  QuizQuestionResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = QuizQuestionResponseBuilder();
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

