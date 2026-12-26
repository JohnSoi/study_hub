//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/submission_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'submission_response.g.dart';

/// Представление сдачи задания студентом.  Attributes:     id: UUID сдачи.     assignment_id: UUID задания.     student_id: UUID студента.     text_answer: Текстовый ответ студента.     original_filename: Исходное имя файла сдачи.     mime_type: MIME-тип файла сдачи.     size_bytes: Размер файла сдачи в байтах.     status: Статус сдачи (`submitted`/`graded`).     is_late: Признак сдачи после срока.     score: Выставленный балл или `null`.     feedback: Обратная связь преподавателя.     graded_by: UUID оценившего пользователя.     graded_at: Время оценивания (UTC).     submitted_at: Время отправки сдачи (UTC).     updated_at: Время последнего изменения (UTC).  Notes:     Ключ хранения файла `file_key` наружу не отдаётся.  Examples:     >>> SubmissionResponse.model_validate(submission)
///
/// Properties:
/// * [id] 
/// * [assignmentId] 
/// * [studentId] 
/// * [textAnswer] 
/// * [originalFilename] 
/// * [mimeType] 
/// * [sizeBytes] 
/// * [status] 
/// * [isLate] 
/// * [score] 
/// * [feedback] 
/// * [gradedBy] 
/// * [gradedAt] 
/// * [submittedAt] 
/// * [updatedAt] 
@BuiltValue()
abstract class SubmissionResponse implements Built<SubmissionResponse, SubmissionResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'assignment_id')
  String get assignmentId;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'text_answer')
  String? get textAnswer;

  @BuiltValueField(wireName: r'original_filename')
  String? get originalFilename;

  @BuiltValueField(wireName: r'mime_type')
  String? get mimeType;

  @BuiltValueField(wireName: r'size_bytes')
  int? get sizeBytes;

  @BuiltValueField(wireName: r'status')
  SubmissionStatus get status;
  // enum statusEnum {  submitted,  graded,  };

  @BuiltValueField(wireName: r'is_late')
  bool get isLate;

  @BuiltValueField(wireName: r'score')
  int? get score;

  @BuiltValueField(wireName: r'feedback')
  String? get feedback;

  @BuiltValueField(wireName: r'graded_by')
  String? get gradedBy;

  @BuiltValueField(wireName: r'graded_at')
  DateTime? get gradedAt;

  @BuiltValueField(wireName: r'submitted_at')
  DateTime get submittedAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  SubmissionResponse._();

  factory SubmissionResponse([void updates(SubmissionResponseBuilder b)]) = _$SubmissionResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SubmissionResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SubmissionResponse> get serializer => _$SubmissionResponseSerializer();
}

class _$SubmissionResponseSerializer implements PrimitiveSerializer<SubmissionResponse> {
  @override
  final Iterable<Type> types = const [SubmissionResponse, _$SubmissionResponse];

  @override
  final String wireName = r'SubmissionResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SubmissionResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'assignment_id';
    yield serializers.serialize(
      object.assignmentId,
      specifiedType: const FullType(String),
    );
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'text_answer';
    yield object.textAnswer == null ? null : serializers.serialize(
      object.textAnswer,
      specifiedType: const FullType.nullable(String),
    );
    yield r'original_filename';
    yield object.originalFilename == null ? null : serializers.serialize(
      object.originalFilename,
      specifiedType: const FullType.nullable(String),
    );
    yield r'mime_type';
    yield object.mimeType == null ? null : serializers.serialize(
      object.mimeType,
      specifiedType: const FullType.nullable(String),
    );
    yield r'size_bytes';
    yield object.sizeBytes == null ? null : serializers.serialize(
      object.sizeBytes,
      specifiedType: const FullType.nullable(int),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(SubmissionStatus),
    );
    yield r'is_late';
    yield serializers.serialize(
      object.isLate,
      specifiedType: const FullType(bool),
    );
    yield r'score';
    yield object.score == null ? null : serializers.serialize(
      object.score,
      specifiedType: const FullType.nullable(int),
    );
    yield r'feedback';
    yield object.feedback == null ? null : serializers.serialize(
      object.feedback,
      specifiedType: const FullType.nullable(String),
    );
    yield r'graded_by';
    yield object.gradedBy == null ? null : serializers.serialize(
      object.gradedBy,
      specifiedType: const FullType.nullable(String),
    );
    yield r'graded_at';
    yield object.gradedAt == null ? null : serializers.serialize(
      object.gradedAt,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'submitted_at';
    yield serializers.serialize(
      object.submittedAt,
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
    SubmissionResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SubmissionResponseBuilder result,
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
        case r'assignment_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.assignmentId = valueDes;
          break;
        case r'student_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentId = valueDes;
          break;
        case r'text_answer':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.textAnswer = valueDes;
          break;
        case r'original_filename':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.originalFilename = valueDes;
          break;
        case r'mime_type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.mimeType = valueDes;
          break;
        case r'size_bytes':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.sizeBytes = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(SubmissionStatus),
          ) as SubmissionStatus;
          result.status = valueDes;
          break;
        case r'is_late':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.isLate = valueDes;
          break;
        case r'score':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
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
        case r'graded_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.gradedBy = valueDes;
          break;
        case r'graded_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.gradedAt = valueDes;
          break;
        case r'submitted_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.submittedAt = valueDes;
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
  SubmissionResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SubmissionResponseBuilder();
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

