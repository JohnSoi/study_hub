//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'review_create_request.g.dart';

/// Тело запроса отзыва студента о курсе.  Attributes:     rating: Оценка курса от 1 до 5.     text: Текст отзыва.  Notes:     Отзыв создаётся в статусе `pending` и публикуется только после     одобрения модератором.  Examples:     >>> ReviewCreateRequest(rating=5, text=\"Отличный курс\")
///
/// Properties:
/// * [rating] 
/// * [text] 
@BuiltValue()
abstract class ReviewCreateRequest implements Built<ReviewCreateRequest, ReviewCreateRequestBuilder> {
  @BuiltValueField(wireName: r'rating')
  int get rating;

  @BuiltValueField(wireName: r'text')
  String get text;

  ReviewCreateRequest._();

  factory ReviewCreateRequest([void updates(ReviewCreateRequestBuilder b)]) = _$ReviewCreateRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ReviewCreateRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ReviewCreateRequest> get serializer => _$ReviewCreateRequestSerializer();
}

class _$ReviewCreateRequestSerializer implements PrimitiveSerializer<ReviewCreateRequest> {
  @override
  final Iterable<Type> types = const [ReviewCreateRequest, _$ReviewCreateRequest];

  @override
  final String wireName = r'ReviewCreateRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ReviewCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'rating';
    yield serializers.serialize(
      object.rating,
      specifiedType: const FullType(int),
    );
    yield r'text';
    yield serializers.serialize(
      object.text,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    ReviewCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ReviewCreateRequestBuilder result,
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
        case r'text':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.text = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ReviewCreateRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ReviewCreateRequestBuilder();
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

