//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'teacher_accrual_summary.g.dart';

/// Сумма начислений преподавателя в разрезе валюты.  Attributes:     currency: Код валюты ISO 4217.     amount_minor: Сумма начислений в минорных единицах.     count: Количество начислений.  Notes:     Сторнированные начисления (`reversed`) не включаются.  Examples:     >>> TeacherAccrualSummary(currency=\"RUB\", amount_minor=7000, count=1)
///
/// Properties:
/// * [currency] 
/// * [amountMinor] 
/// * [count] 
@BuiltValue()
abstract class TeacherAccrualSummary implements Built<TeacherAccrualSummary, TeacherAccrualSummaryBuilder> {
  @BuiltValueField(wireName: r'currency')
  String get currency;

  @BuiltValueField(wireName: r'amount_minor')
  int get amountMinor;

  @BuiltValueField(wireName: r'count')
  int get count;

  TeacherAccrualSummary._();

  factory TeacherAccrualSummary([void updates(TeacherAccrualSummaryBuilder b)]) = _$TeacherAccrualSummary;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(TeacherAccrualSummaryBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<TeacherAccrualSummary> get serializer => _$TeacherAccrualSummarySerializer();
}

class _$TeacherAccrualSummarySerializer implements PrimitiveSerializer<TeacherAccrualSummary> {
  @override
  final Iterable<Type> types = const [TeacherAccrualSummary, _$TeacherAccrualSummary];

  @override
  final String wireName = r'TeacherAccrualSummary';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    TeacherAccrualSummary object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'currency';
    yield serializers.serialize(
      object.currency,
      specifiedType: const FullType(String),
    );
    yield r'amount_minor';
    yield serializers.serialize(
      object.amountMinor,
      specifiedType: const FullType(int),
    );
    yield r'count';
    yield serializers.serialize(
      object.count,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    TeacherAccrualSummary object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required TeacherAccrualSummaryBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'currency':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.currency = valueDes;
          break;
        case r'amount_minor':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.amountMinor = valueDes;
          break;
        case r'count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.count = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  TeacherAccrualSummary deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = TeacherAccrualSummaryBuilder();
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

