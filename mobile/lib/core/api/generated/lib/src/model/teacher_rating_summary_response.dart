//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/teacher_rating_response.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'teacher_rating_summary_response.g.dart';

/// Сводка оценок преподавателя с учётом роли смотрящего.  Attributes:     teacher_id: UUID преподавателя.     ratings_count: Общее количество оценок.     average_rating: Средняя оценка или `null`, если оценок нет.     public_average_rating: Публичная средняя или `null` до порога         `TEACHER_RATING_MIN_COUNT`.     enough_ratings: Признак достаточности оценок для публичной средней.     min_ratings_count: Порог количества оценок для публичной средней.     approved_comments: Одобренные публичные комментарии без имён авторов.     ratings: Полные оценки с авторами (только для админа, директора и         завуча своих групп); иначе пустой список.  Notes:     Преподаватель и студенты не видят авторов чужих оценок; преподаватель     видит только агрегаты и одобренные комментарии.  Examples:     >>> TeacherRatingSummaryResponse(...)
///
/// Properties:
/// * [teacherId] 
/// * [ratingsCount] 
/// * [averageRating] 
/// * [publicAverageRating] 
/// * [enoughRatings] 
/// * [minRatingsCount] 
/// * [approvedComments] 
/// * [ratings] 
@BuiltValue()
abstract class TeacherRatingSummaryResponse implements Built<TeacherRatingSummaryResponse, TeacherRatingSummaryResponseBuilder> {
  @BuiltValueField(wireName: r'teacher_id')
  String get teacherId;

  @BuiltValueField(wireName: r'ratings_count')
  int get ratingsCount;

  @BuiltValueField(wireName: r'average_rating')
  num? get averageRating;

  @BuiltValueField(wireName: r'public_average_rating')
  num? get publicAverageRating;

  @BuiltValueField(wireName: r'enough_ratings')
  bool get enoughRatings;

  @BuiltValueField(wireName: r'min_ratings_count')
  int get minRatingsCount;

  @BuiltValueField(wireName: r'approved_comments')
  BuiltList<String> get approvedComments;

  @BuiltValueField(wireName: r'ratings')
  BuiltList<TeacherRatingResponse> get ratings;

  TeacherRatingSummaryResponse._();

  factory TeacherRatingSummaryResponse([void updates(TeacherRatingSummaryResponseBuilder b)]) = _$TeacherRatingSummaryResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(TeacherRatingSummaryResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<TeacherRatingSummaryResponse> get serializer => _$TeacherRatingSummaryResponseSerializer();
}

class _$TeacherRatingSummaryResponseSerializer implements PrimitiveSerializer<TeacherRatingSummaryResponse> {
  @override
  final Iterable<Type> types = const [TeacherRatingSummaryResponse, _$TeacherRatingSummaryResponse];

  @override
  final String wireName = r'TeacherRatingSummaryResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    TeacherRatingSummaryResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'teacher_id';
    yield serializers.serialize(
      object.teacherId,
      specifiedType: const FullType(String),
    );
    yield r'ratings_count';
    yield serializers.serialize(
      object.ratingsCount,
      specifiedType: const FullType(int),
    );
    yield r'average_rating';
    yield object.averageRating == null ? null : serializers.serialize(
      object.averageRating,
      specifiedType: const FullType.nullable(num),
    );
    yield r'public_average_rating';
    yield object.publicAverageRating == null ? null : serializers.serialize(
      object.publicAverageRating,
      specifiedType: const FullType.nullable(num),
    );
    yield r'enough_ratings';
    yield serializers.serialize(
      object.enoughRatings,
      specifiedType: const FullType(bool),
    );
    yield r'min_ratings_count';
    yield serializers.serialize(
      object.minRatingsCount,
      specifiedType: const FullType(int),
    );
    yield r'approved_comments';
    yield serializers.serialize(
      object.approvedComments,
      specifiedType: const FullType(BuiltList, [FullType(String)]),
    );
    yield r'ratings';
    yield serializers.serialize(
      object.ratings,
      specifiedType: const FullType(BuiltList, [FullType(TeacherRatingResponse)]),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    TeacherRatingSummaryResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required TeacherRatingSummaryResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'teacher_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.teacherId = valueDes;
          break;
        case r'ratings_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.ratingsCount = valueDes;
          break;
        case r'average_rating':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.averageRating = valueDes;
          break;
        case r'public_average_rating':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.publicAverageRating = valueDes;
          break;
        case r'enough_ratings':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.enoughRatings = valueDes;
          break;
        case r'min_ratings_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.minRatingsCount = valueDes;
          break;
        case r'approved_comments':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(String)]),
          ) as BuiltList<String>;
          result.approvedComments.replace(valueDes);
          break;
        case r'ratings':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(TeacherRatingResponse)]),
          ) as BuiltList<TeacherRatingResponse>;
          result.ratings.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  TeacherRatingSummaryResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = TeacherRatingSummaryResponseBuilder();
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

