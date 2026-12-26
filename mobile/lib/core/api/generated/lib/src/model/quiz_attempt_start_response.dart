//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/quiz_student_question_response.dart';
import 'package:studyhub_api/src/model/quiz_attempt_status.dart';
import 'package:built_value/json_object.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_attempt_start_response.g.dart';

/// Представление начатой попытки теста с вопросами без правильных ответов.  Attributes:     id: UUID попытки.     quiz_id: UUID теста.     student_id: UUID студента.     attempt_number: Номер попытки.     status: Статус попытки (`in_progress`/`completed`/`expired`).     started_at: Время начала попытки (UTC).     expires_at: Время истечения попытки (UTC).     completed_at: Время завершения попытки (UTC).     answers: Сохранённые ответы студента (JSON-объект).     score_percent: Результат в процентах или `null`.     passed: Признак прохождения теста или `null`.     questions: Вопросы теста без правильных ответов.  Notes:     Если у студента уже есть активная неистёкшая попытка, возвращается она.  Examples:     >>> QuizAttemptStartResponse(...)
///
/// Properties:
/// * [id] 
/// * [quizId] 
/// * [studentId] 
/// * [attemptNumber] 
/// * [status] 
/// * [startedAt] 
/// * [expiresAt] 
/// * [completedAt] 
/// * [answers] 
/// * [scorePercent] 
/// * [passed] 
/// * [questions] 
@BuiltValue()
abstract class QuizAttemptStartResponse implements Built<QuizAttemptStartResponse, QuizAttemptStartResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'quiz_id')
  String get quizId;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'attempt_number')
  int get attemptNumber;

  @BuiltValueField(wireName: r'status')
  QuizAttemptStatus get status;
  // enum statusEnum {  in_progress,  completed,  expired,  };

  @BuiltValueField(wireName: r'started_at')
  DateTime get startedAt;

  @BuiltValueField(wireName: r'expires_at')
  DateTime get expiresAt;

  @BuiltValueField(wireName: r'completed_at')
  DateTime? get completedAt;

  @BuiltValueField(wireName: r'answers')
  JsonObject get answers;

  @BuiltValueField(wireName: r'score_percent')
  int? get scorePercent;

  @BuiltValueField(wireName: r'passed')
  bool? get passed;

  @BuiltValueField(wireName: r'questions')
  BuiltList<QuizStudentQuestionResponse> get questions;

  QuizAttemptStartResponse._();

  factory QuizAttemptStartResponse([void updates(QuizAttemptStartResponseBuilder b)]) = _$QuizAttemptStartResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(QuizAttemptStartResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<QuizAttemptStartResponse> get serializer => _$QuizAttemptStartResponseSerializer();
}

class _$QuizAttemptStartResponseSerializer implements PrimitiveSerializer<QuizAttemptStartResponse> {
  @override
  final Iterable<Type> types = const [QuizAttemptStartResponse, _$QuizAttemptStartResponse];

  @override
  final String wireName = r'QuizAttemptStartResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    QuizAttemptStartResponse object, {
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
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'attempt_number';
    yield serializers.serialize(
      object.attemptNumber,
      specifiedType: const FullType(int),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(QuizAttemptStatus),
    );
    yield r'started_at';
    yield serializers.serialize(
      object.startedAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'expires_at';
    yield serializers.serialize(
      object.expiresAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'completed_at';
    yield object.completedAt == null ? null : serializers.serialize(
      object.completedAt,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'answers';
    yield serializers.serialize(
      object.answers,
      specifiedType: const FullType(JsonObject),
    );
    yield r'score_percent';
    yield object.scorePercent == null ? null : serializers.serialize(
      object.scorePercent,
      specifiedType: const FullType.nullable(int),
    );
    yield r'passed';
    yield object.passed == null ? null : serializers.serialize(
      object.passed,
      specifiedType: const FullType.nullable(bool),
    );
    yield r'questions';
    yield serializers.serialize(
      object.questions,
      specifiedType: const FullType(BuiltList, [FullType(QuizStudentQuestionResponse)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    QuizAttemptStartResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required QuizAttemptStartResponseBuilder result,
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
        case r'student_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentId = valueDes;
          break;
        case r'attempt_number':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.attemptNumber = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(QuizAttemptStatus),
          ) as QuizAttemptStatus;
          result.status = valueDes;
          break;
        case r'started_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.startedAt = valueDes;
          break;
        case r'expires_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.expiresAt = valueDes;
          break;
        case r'completed_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.completedAt = valueDes;
          break;
        case r'answers':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(JsonObject),
          ) as JsonObject;
          result.answers = valueDes;
          break;
        case r'score_percent':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.scorePercent = valueDes;
          break;
        case r'passed':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(bool),
          ) as bool?;
          if (valueDes == null) continue;
          result.passed = valueDes;
          break;
        case r'questions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(QuizStudentQuestionResponse)]),
          ) as BuiltList<QuizStudentQuestionResponse>;
          result.questions.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  QuizAttemptStartResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = QuizAttemptStartResponseBuilder();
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

