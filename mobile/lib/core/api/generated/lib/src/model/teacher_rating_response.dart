//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/moderation_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'teacher_rating_response.g.dart';

/// Представление оценки преподавателя студентом.  Attributes:     id: UUID оценки.     teacher_id: UUID преподавателя.     student_id: UUID студента-автора.     rating: Оценка преподавателя 1–5.     comment: Текст комментария или `null`.     comment_status: Статус модерации комментария или `null`.     comment_is_public: Признак публикации комментария.     moderated_by: UUID модератора.     moderated_at: Время решения модератора (UTC).     moderation_reason: Причина решения модератора.     created_at: Время создания оценки (UTC).     updated_at: Время последнего изменения оценки (UTC).  Notes:     Числовая оценка учитывается сразу, независимо от модерации комментария.  Examples:     >>> TeacherRatingResponse.model_validate(rating)
///
/// Properties:
/// * [id] 
/// * [teacherId] 
/// * [studentId] 
/// * [rating] 
/// * [comment] 
/// * [commentStatus] 
/// * [commentIsPublic] 
/// * [moderatedBy] 
/// * [moderatedAt] 
/// * [moderationReason] 
/// * [createdAt] 
/// * [updatedAt] 
@BuiltValue()
abstract class TeacherRatingResponse implements Built<TeacherRatingResponse, TeacherRatingResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'teacher_id')
  String get teacherId;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'rating')
  int get rating;

  @BuiltValueField(wireName: r'comment')
  String? get comment;

  @BuiltValueField(wireName: r'comment_status')
  ModerationStatus? get commentStatus;
  // enum commentStatusEnum {  pending,  approved,  rejected,  };

  @BuiltValueField(wireName: r'comment_is_public')
  bool get commentIsPublic;

  @BuiltValueField(wireName: r'moderated_by')
  String? get moderatedBy;

  @BuiltValueField(wireName: r'moderated_at')
  DateTime? get moderatedAt;

  @BuiltValueField(wireName: r'moderation_reason')
  String? get moderationReason;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  TeacherRatingResponse._();

  factory TeacherRatingResponse([void updates(TeacherRatingResponseBuilder b)]) = _$TeacherRatingResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(TeacherRatingResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<TeacherRatingResponse> get serializer => _$TeacherRatingResponseSerializer();
}

class _$TeacherRatingResponseSerializer implements PrimitiveSerializer<TeacherRatingResponse> {
  @override
  final Iterable<Type> types = const [TeacherRatingResponse, _$TeacherRatingResponse];

  @override
  final String wireName = r'TeacherRatingResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    TeacherRatingResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'teacher_id';
    yield serializers.serialize(
      object.teacherId,
      specifiedType: const FullType(String),
    );
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'rating';
    yield serializers.serialize(
      object.rating,
      specifiedType: const FullType(int),
    );
    yield r'comment';
    yield object.comment == null ? null : serializers.serialize(
      object.comment,
      specifiedType: const FullType.nullable(String),
    );
    yield r'comment_status';
    yield object.commentStatus == null ? null : serializers.serialize(
      object.commentStatus,
      specifiedType: const FullType.nullable(ModerationStatus),
    );
    yield r'comment_is_public';
    yield serializers.serialize(
      object.commentIsPublic,
      specifiedType: const FullType(bool),
    );
    yield r'moderated_by';
    yield object.moderatedBy == null ? null : serializers.serialize(
      object.moderatedBy,
      specifiedType: const FullType.nullable(String),
    );
    yield r'moderated_at';
    yield object.moderatedAt == null ? null : serializers.serialize(
      object.moderatedAt,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'moderation_reason';
    yield object.moderationReason == null ? null : serializers.serialize(
      object.moderationReason,
      specifiedType: const FullType.nullable(String),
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
    TeacherRatingResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required TeacherRatingResponseBuilder result,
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
        case r'teacher_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.teacherId = valueDes;
          break;
        case r'student_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentId = valueDes;
          break;
        case r'rating':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.rating = valueDes;
          break;
        case r'comment':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.comment = valueDes;
          break;
        case r'comment_status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(ModerationStatus),
          ) as ModerationStatus?;
          if (valueDes == null) continue;
          result.commentStatus = valueDes;
          break;
        case r'comment_is_public':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.commentIsPublic = valueDes;
          break;
        case r'moderated_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.moderatedBy = valueDes;
          break;
        case r'moderated_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.moderatedAt = valueDes;
          break;
        case r'moderation_reason':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.moderationReason = valueDes;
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
  TeacherRatingResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = TeacherRatingResponseBuilder();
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

