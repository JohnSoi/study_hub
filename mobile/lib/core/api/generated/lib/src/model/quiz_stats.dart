//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_stats.g.dart';

/// Статистика попыток тестов за период.  Attributes:     attempts_total: Всего попыток, начатых за период.     completed_total: Завершённых попыток с результатом.     passed_total: Успешных попыток.     average_score_percent: Средний результат завершённых попыток или `null`.  Notes:     Истёкшие и незавершённые попытки учитываются только в `attempts_total`.  Examples:     >>> QuizStats(     ...     attempts_total=3,     ...     completed_total=2,     ...     passed_total=1,     ...     average_score_percent=70.0,     ... )
///
/// Properties:
/// * [attemptsTotal] 
/// * [completedTotal] 
/// * [passedTotal] 
/// * [averageScorePercent] 
@BuiltValue()
abstract class QuizStats implements Built<QuizStats, QuizStatsBuilder> {
  @BuiltValueField(wireName: r'attempts_total')
  int get attemptsTotal;

  @BuiltValueField(wireName: r'completed_total')
  int get completedTotal;

  @BuiltValueField(wireName: r'passed_total')
  int get passedTotal;

  @BuiltValueField(wireName: r'average_score_percent')
  num? get averageScorePercent;

  QuizStats._();

  factory QuizStats([void updates(QuizStatsBuilder b)]) = _$QuizStats;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(QuizStatsBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<QuizStats> get serializer => _$QuizStatsSerializer();
}

class _$QuizStatsSerializer implements PrimitiveSerializer<QuizStats> {
  @override
  final Iterable<Type> types = const [QuizStats, _$QuizStats];

  @override
  final String wireName = r'QuizStats';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    QuizStats object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'attempts_total';
    yield serializers.serialize(
      object.attemptsTotal,
      specifiedType: const FullType(int),
    );
    yield r'completed_total';
    yield serializers.serialize(
      object.completedTotal,
      specifiedType: const FullType(int),
    );
    yield r'passed_total';
    yield serializers.serialize(
      object.passedTotal,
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
    QuizStats object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required QuizStatsBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'attempts_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.attemptsTotal = valueDes;
          break;
        case r'completed_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.completedTotal = valueDes;
          break;
        case r'passed_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.passedTotal = valueDes;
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
  QuizStats deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = QuizStatsBuilder();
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

