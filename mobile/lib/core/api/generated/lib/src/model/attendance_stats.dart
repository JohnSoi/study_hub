//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'attendance_stats.g.dart';

/// Агрегированная статистика посещаемости.  Attributes:     total_marks: Всего отметок посещаемости.     present: Количество отметок `present`.     late: Количество отметок `late`.     absent: Количество отметок `absent`.     excused: Количество отметок `excused`.     makeup_attended: Количество отметок `makeup_attended`.     attended: Количество засчитанных посещений (present + late + makeup_attended).     attendance_rate_percent: Доля засчитанных посещений в процентах или `null`.  Notes:     Процент считается по всем отметкам периода, включая уважительные пропуски.  Examples:     >>> AttendanceStats(     ...     total_marks=2,     ...     present=1,     ...     late=0,     ...     absent=1,     ...     excused=0,     ...     makeup_attended=0,     ...     attended=1,     ...     attendance_rate_percent=50.0,     ... )
///
/// Properties:
/// * [totalMarks] 
/// * [present] 
/// * [late_] 
/// * [absent] 
/// * [excused] 
/// * [makeupAttended] 
/// * [attended] 
/// * [attendanceRatePercent] 
@BuiltValue()
abstract class AttendanceStats implements Built<AttendanceStats, AttendanceStatsBuilder> {
  @BuiltValueField(wireName: r'total_marks')
  int get totalMarks;

  @BuiltValueField(wireName: r'present')
  int get present;

  @BuiltValueField(wireName: r'late')
  int get late_;

  @BuiltValueField(wireName: r'absent')
  int get absent;

  @BuiltValueField(wireName: r'excused')
  int get excused;

  @BuiltValueField(wireName: r'makeup_attended')
  int get makeupAttended;

  @BuiltValueField(wireName: r'attended')
  int get attended;

  @BuiltValueField(wireName: r'attendance_rate_percent')
  num? get attendanceRatePercent;

  AttendanceStats._();

  factory AttendanceStats([void updates(AttendanceStatsBuilder b)]) = _$AttendanceStats;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AttendanceStatsBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AttendanceStats> get serializer => _$AttendanceStatsSerializer();
}

class _$AttendanceStatsSerializer implements PrimitiveSerializer<AttendanceStats> {
  @override
  final Iterable<Type> types = const [AttendanceStats, _$AttendanceStats];

  @override
  final String wireName = r'AttendanceStats';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AttendanceStats object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'total_marks';
    yield serializers.serialize(
      object.totalMarks,
      specifiedType: const FullType(int),
    );
    yield r'present';
    yield serializers.serialize(
      object.present,
      specifiedType: const FullType(int),
    );
    yield r'late';
    yield serializers.serialize(
      object.late_,
      specifiedType: const FullType(int),
    );
    yield r'absent';
    yield serializers.serialize(
      object.absent,
      specifiedType: const FullType(int),
    );
    yield r'excused';
    yield serializers.serialize(
      object.excused,
      specifiedType: const FullType(int),
    );
    yield r'makeup_attended';
    yield serializers.serialize(
      object.makeupAttended,
      specifiedType: const FullType(int),
    );
    yield r'attended';
    yield serializers.serialize(
      object.attended,
      specifiedType: const FullType(int),
    );
    yield r'attendance_rate_percent';
    yield object.attendanceRatePercent == null ? null : serializers.serialize(
      object.attendanceRatePercent,
      specifiedType: const FullType.nullable(num),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    AttendanceStats object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AttendanceStatsBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'total_marks':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.totalMarks = valueDes;
          break;
        case r'present':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.present = valueDes;
          break;
        case r'late':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.late_ = valueDes;
          break;
        case r'absent':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.absent = valueDes;
          break;
        case r'excused':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.excused = valueDes;
          break;
        case r'makeup_attended':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.makeupAttended = valueDes;
          break;
        case r'attended':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.attended = valueDes;
          break;
        case r'attendance_rate_percent':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.attendanceRatePercent = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AttendanceStats deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AttendanceStatsBuilder();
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

