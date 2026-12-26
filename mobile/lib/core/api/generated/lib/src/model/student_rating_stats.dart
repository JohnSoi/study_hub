//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'student_rating_stats.g.dart';

/// Статистика оценок преподавателей, выставленных студентом за период.  Attributes:     ratings_given_count: Количество оценок, созданных/обновлённых за период.     average_rating_given: Средняя выставленная оценка или `null`.  Notes:     Учитываются только числовые оценки; комментарии не раскрываются.  Examples:     >>> StudentRatingStats(ratings_given_count=2, average_rating_given=4.5)
///
/// Properties:
/// * [ratingsGivenCount] 
/// * [averageRatingGiven] 
@BuiltValue()
abstract class StudentRatingStats implements Built<StudentRatingStats, StudentRatingStatsBuilder> {
  @BuiltValueField(wireName: r'ratings_given_count')
  int get ratingsGivenCount;

  @BuiltValueField(wireName: r'average_rating_given')
  num? get averageRatingGiven;

  StudentRatingStats._();

  factory StudentRatingStats([void updates(StudentRatingStatsBuilder b)]) = _$StudentRatingStats;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(StudentRatingStatsBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<StudentRatingStats> get serializer => _$StudentRatingStatsSerializer();
}

class _$StudentRatingStatsSerializer implements PrimitiveSerializer<StudentRatingStats> {
  @override
  final Iterable<Type> types = const [StudentRatingStats, _$StudentRatingStats];

  @override
  final String wireName = r'StudentRatingStats';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    StudentRatingStats object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'ratings_given_count';
    yield serializers.serialize(
      object.ratingsGivenCount,
      specifiedType: const FullType(int),
    );
    yield r'average_rating_given';
    yield object.averageRatingGiven == null ? null : serializers.serialize(
      object.averageRatingGiven,
      specifiedType: const FullType.nullable(num),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    StudentRatingStats object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required StudentRatingStatsBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'ratings_given_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.ratingsGivenCount = valueDes;
          break;
        case r'average_rating_given':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.averageRatingGiven = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  StudentRatingStats deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = StudentRatingStatsBuilder();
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

