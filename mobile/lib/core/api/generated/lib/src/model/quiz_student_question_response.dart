//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/question_type.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_student_question_response.g.dart';

/// Представление вопроса теста для студента без правильного ответа.  Attributes:     id: UUID вопроса.     type: Тип вопроса.     text: Текст вопроса.     options: Варианты ответа или `null`.     points: Количество баллов за вопрос.     position: Позиция вопроса в тесте.  Notes:     Поле `correct_answer` намеренно отсутствует.  Examples:     >>> QuizStudentQuestionResponse(id=question.id, type=\"short_text\", text=\"...\", points=1, position=1)
///
/// Properties:
/// * [id] 
/// * [type] 
/// * [text] 
/// * [options] 
/// * [points] 
/// * [position] 
@BuiltValue()
abstract class QuizStudentQuestionResponse implements Built<QuizStudentQuestionResponse, QuizStudentQuestionResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'type')
  QuestionType get type;
  // enum typeEnum {  single_choice,  multiple_choice,  short_text,  };

  @BuiltValueField(wireName: r'text')
  String get text;

  @BuiltValueField(wireName: r'options')
  BuiltList<String>? get options;

  @BuiltValueField(wireName: r'points')
  int get points;

  @BuiltValueField(wireName: r'position')
  int get position;

  QuizStudentQuestionResponse._();

  factory QuizStudentQuestionResponse([void updates(QuizStudentQuestionResponseBuilder b)]) = _$QuizStudentQuestionResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(QuizStudentQuestionResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<QuizStudentQuestionResponse> get serializer => _$QuizStudentQuestionResponseSerializer();
}

class _$QuizStudentQuestionResponseSerializer implements PrimitiveSerializer<QuizStudentQuestionResponse> {
  @override
  final Iterable<Type> types = const [QuizStudentQuestionResponse, _$QuizStudentQuestionResponse];

  @override
  final String wireName = r'QuizStudentQuestionResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    QuizStudentQuestionResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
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
  }

  @override
  Object serialize(
    Serializers serializers,
    QuizStudentQuestionResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required QuizStudentQuestionResponseBuilder result,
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
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  QuizStudentQuestionResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = QuizStudentQuestionResponseBuilder();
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

