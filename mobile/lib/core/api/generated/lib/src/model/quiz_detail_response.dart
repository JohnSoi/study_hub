//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/quiz_question_response.dart';
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/quiz_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_detail_response.g.dart';

/// Детальное представление теста с вопросами и правильными ответами.  Attributes:     questions: Вопросы теста с правильными ответами.  Notes:     Доступно только сотрудникам с правом управления тестом.  Examples:     >>> QuizDetailResponse(**QuizResponse.model_validate(quiz).model_dump(), questions=[])
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [planItemId] 
/// * [title] 
/// * [description] 
/// * [timeLimitMinutes] 
/// * [maxAttempts] 
/// * [passingScore] 
/// * [shuffleQuestions] 
/// * [availableFrom] 
/// * [availableUntil] 
/// * [status] 
/// * [createdBy] 
/// * [createdVia] 
/// * [createdAt] 
/// * [updatedAt] 
/// * [questions] 
@BuiltValue()
abstract class QuizDetailResponse implements Built<QuizDetailResponse, QuizDetailResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'plan_item_id')
  String? get planItemId;

  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'description')
  String? get description;

  @BuiltValueField(wireName: r'time_limit_minutes')
  int? get timeLimitMinutes;

  @BuiltValueField(wireName: r'max_attempts')
  int get maxAttempts;

  @BuiltValueField(wireName: r'passing_score')
  int get passingScore;

  @BuiltValueField(wireName: r'shuffle_questions')
  bool get shuffleQuestions;

  @BuiltValueField(wireName: r'available_from')
  DateTime? get availableFrom;

  @BuiltValueField(wireName: r'available_until')
  DateTime? get availableUntil;

  @BuiltValueField(wireName: r'status')
  QuizStatus get status;
  // enum statusEnum {  draft,  published,  archived,  };

  @BuiltValueField(wireName: r'created_by')
  String? get createdBy;

  @BuiltValueField(wireName: r'created_via')
  String get createdVia;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  @BuiltValueField(wireName: r'questions')
  BuiltList<QuizQuestionResponse> get questions;

  QuizDetailResponse._();

  factory QuizDetailResponse([void updates(QuizDetailResponseBuilder b)]) = _$QuizDetailResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(QuizDetailResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<QuizDetailResponse> get serializer => _$QuizDetailResponseSerializer();
}

class _$QuizDetailResponseSerializer implements PrimitiveSerializer<QuizDetailResponse> {
  @override
  final Iterable<Type> types = const [QuizDetailResponse, _$QuizDetailResponse];

  @override
  final String wireName = r'QuizDetailResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    QuizDetailResponse object, {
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
    yield r'plan_item_id';
    yield object.planItemId == null ? null : serializers.serialize(
      object.planItemId,
      specifiedType: const FullType.nullable(String),
    );
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    yield r'description';
    yield object.description == null ? null : serializers.serialize(
      object.description,
      specifiedType: const FullType.nullable(String),
    );
    yield r'time_limit_minutes';
    yield object.timeLimitMinutes == null ? null : serializers.serialize(
      object.timeLimitMinutes,
      specifiedType: const FullType.nullable(int),
    );
    yield r'max_attempts';
    yield serializers.serialize(
      object.maxAttempts,
      specifiedType: const FullType(int),
    );
    yield r'passing_score';
    yield serializers.serialize(
      object.passingScore,
      specifiedType: const FullType(int),
    );
    yield r'shuffle_questions';
    yield serializers.serialize(
      object.shuffleQuestions,
      specifiedType: const FullType(bool),
    );
    yield r'available_from';
    yield object.availableFrom == null ? null : serializers.serialize(
      object.availableFrom,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'available_until';
    yield object.availableUntil == null ? null : serializers.serialize(
      object.availableUntil,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(QuizStatus),
    );
    yield r'created_by';
    yield object.createdBy == null ? null : serializers.serialize(
      object.createdBy,
      specifiedType: const FullType.nullable(String),
    );
    yield r'created_via';
    yield serializers.serialize(
      object.createdVia,
      specifiedType: const FullType(String),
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
    yield r'questions';
    yield serializers.serialize(
      object.questions,
      specifiedType: const FullType(BuiltList, [FullType(QuizQuestionResponse)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    QuizDetailResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required QuizDetailResponseBuilder result,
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
        case r'plan_item_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.planItemId = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'description':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.description = valueDes;
          break;
        case r'time_limit_minutes':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.timeLimitMinutes = valueDes;
          break;
        case r'max_attempts':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.maxAttempts = valueDes;
          break;
        case r'passing_score':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.passingScore = valueDes;
          break;
        case r'shuffle_questions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.shuffleQuestions = valueDes;
          break;
        case r'available_from':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.availableFrom = valueDes;
          break;
        case r'available_until':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.availableUntil = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(QuizStatus),
          ) as QuizStatus;
          result.status = valueDes;
          break;
        case r'created_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.createdBy = valueDes;
          break;
        case r'created_via':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.createdVia = valueDes;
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
        case r'questions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(QuizQuestionResponse)]),
          ) as BuiltList<QuizQuestionResponse>;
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
  QuizDetailResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = QuizDetailResponseBuilder();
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

