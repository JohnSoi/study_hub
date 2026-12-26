//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'teacher_rating_upsert_request.g.dart';

/// Тело запроса создания или изменения оценки преподавателя студентом.  Attributes:     rating: Оценка преподавателя от 1 до 5.     comment: Необязательный текстовый комментарий.  Notes:     Одна актуальная оценка на пару «студент — преподаватель»; при изменении     комментария он повторно отправляется на модерацию.  Examples:     >>> TeacherRatingUpsertRequest(rating=5, comment=\"Отличный преподаватель\")
///
/// Properties:
/// * [rating] 
/// * [comment] 
@BuiltValue()
abstract class TeacherRatingUpsertRequest implements Built<TeacherRatingUpsertRequest, TeacherRatingUpsertRequestBuilder> {
  @BuiltValueField(wireName: r'rating')
  int get rating;

  @BuiltValueField(wireName: r'comment')
  String? get comment;

  TeacherRatingUpsertRequest._();

  factory TeacherRatingUpsertRequest([void updates(TeacherRatingUpsertRequestBuilder b)]) = _$TeacherRatingUpsertRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(TeacherRatingUpsertRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<TeacherRatingUpsertRequest> get serializer => _$TeacherRatingUpsertRequestSerializer();
}

class _$TeacherRatingUpsertRequestSerializer implements PrimitiveSerializer<TeacherRatingUpsertRequest> {
  @override
  final Iterable<Type> types = const [TeacherRatingUpsertRequest, _$TeacherRatingUpsertRequest];

  @override
  final String wireName = r'TeacherRatingUpsertRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    TeacherRatingUpsertRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'rating';
    yield serializers.serialize(
      object.rating,
      specifiedType: const FullType(int),
    );
    if (object.comment != null) {
      yield r'comment';
      yield serializers.serialize(
        object.comment,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    TeacherRatingUpsertRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required TeacherRatingUpsertRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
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
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  TeacherRatingUpsertRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = TeacherRatingUpsertRequestBuilder();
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

