//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/date.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'analytics_period_info.g.dart';

/// Параметры периода отчёта.  Attributes:     from_date: Начальная локальная дата периода.     to_date: Конечная локальная дата периода.     timezone: Часовой пояс интерпретации дат (IANA).  Notes:     Границы периода включают обе даты в указанном часовом поясе.  Examples:     >>> AnalyticsPeriodInfo(from_date=date(2027, 1, 1), to_date=date(2027, 1, 31), timezone=\"UTC\")
///
/// Properties:
/// * [fromDate] 
/// * [toDate] 
/// * [timezone] 
@BuiltValue()
abstract class AnalyticsPeriodInfo implements Built<AnalyticsPeriodInfo, AnalyticsPeriodInfoBuilder> {
  @BuiltValueField(wireName: r'from_date')
  Date get fromDate;

  @BuiltValueField(wireName: r'to_date')
  Date get toDate;

  @BuiltValueField(wireName: r'timezone')
  String get timezone;

  AnalyticsPeriodInfo._();

  factory AnalyticsPeriodInfo([void updates(AnalyticsPeriodInfoBuilder b)]) = _$AnalyticsPeriodInfo;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AnalyticsPeriodInfoBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AnalyticsPeriodInfo> get serializer => _$AnalyticsPeriodInfoSerializer();
}

class _$AnalyticsPeriodInfoSerializer implements PrimitiveSerializer<AnalyticsPeriodInfo> {
  @override
  final Iterable<Type> types = const [AnalyticsPeriodInfo, _$AnalyticsPeriodInfo];

  @override
  final String wireName = r'AnalyticsPeriodInfo';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AnalyticsPeriodInfo object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'from_date';
    yield serializers.serialize(
      object.fromDate,
      specifiedType: const FullType(Date),
    );
    yield r'to_date';
    yield serializers.serialize(
      object.toDate,
      specifiedType: const FullType(Date),
    );
    yield r'timezone';
    yield serializers.serialize(
      object.timezone,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    AnalyticsPeriodInfo object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AnalyticsPeriodInfoBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'from_date':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(Date),
          ) as Date;
          result.fromDate = valueDes;
          break;
        case r'to_date':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(Date),
          ) as Date;
          result.toDate = valueDes;
          break;
        case r'timezone':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.timezone = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AnalyticsPeriodInfo deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AnalyticsPeriodInfoBuilder();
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

