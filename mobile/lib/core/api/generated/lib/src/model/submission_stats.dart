//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'submission_stats.g.dart';

/// Статистика сдач заданий одного студента за период.  Attributes:     submissions_total: Сдач, отправленных за период.     graded_total: Оценённых сдач среди отправленных за период.     late_total: Просроченных сдач среди отправленных за период.     average_score_percent: Средний процент выполнения оценённых сдач или `null`.  Notes:     Используется отчётом по студенту.  Examples:     >>> SubmissionStats(submissions_total=2, graded_total=1, late_total=0, average_score_percent=90.0)
///
/// Properties:
/// * [submissionsTotal] 
/// * [gradedTotal] 
/// * [lateTotal] 
/// * [averageScorePercent] 
@BuiltValue()
abstract class SubmissionStats implements Built<SubmissionStats, SubmissionStatsBuilder> {
  @BuiltValueField(wireName: r'submissions_total')
  int get submissionsTotal;

  @BuiltValueField(wireName: r'graded_total')
  int get gradedTotal;

  @BuiltValueField(wireName: r'late_total')
  int get lateTotal;

  @BuiltValueField(wireName: r'average_score_percent')
  num? get averageScorePercent;

  SubmissionStats._();

  factory SubmissionStats([void updates(SubmissionStatsBuilder b)]) = _$SubmissionStats;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(SubmissionStatsBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<SubmissionStats> get serializer => _$SubmissionStatsSerializer();
}

class _$SubmissionStatsSerializer implements PrimitiveSerializer<SubmissionStats> {
  @override
  final Iterable<Type> types = const [SubmissionStats, _$SubmissionStats];

  @override
  final String wireName = r'SubmissionStats';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    SubmissionStats object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'submissions_total';
    yield serializers.serialize(
      object.submissionsTotal,
      specifiedType: const FullType(int),
    );
    yield r'graded_total';
    yield serializers.serialize(
      object.gradedTotal,
      specifiedType: const FullType(int),
    );
    yield r'late_total';
    yield serializers.serialize(
      object.lateTotal,
      specifiedType: const FullType(int),
    );
    yield r'average_score_percent';
    yield object.averageScorePercent == null ? null : serializers.serialize(
      object.averageScorePercent,
      specifiedType: const FullType.nullable(num),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    SubmissionStats object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required SubmissionStatsBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'submissions_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.submissionsTotal = valueDes;
          break;
        case r'graded_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.gradedTotal = valueDes;
          break;
        case r'late_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.lateTotal = valueDes;
          break;
        case r'average_score_percent':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.averageScorePercent = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  SubmissionStats deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = SubmissionStatsBuilder();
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

