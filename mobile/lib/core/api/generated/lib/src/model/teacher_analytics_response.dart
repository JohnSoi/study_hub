//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/teacher_accrual_summary.dart';
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/attendance_stats.dart';
import 'package:studyhub_api/src/model/analytics_period_info.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'teacher_analytics_response.g.dart';

/// Отчёт по преподавателю за период.  Attributes:     teacher_id: UUID преподавателя.     period: Параметры периода отчёта.     lessons_total: Всего занятий преподавателя, начинающихся в периоде.     lessons_held: Проведённых занятий преподавателя за период.     teaching_hours: Часы проведённых занятий за период.     active_groups_total: Количество групп с активным назначением преподавателя.     attendance: Посещаемость занятий преподавателя за период.     accruals_count: Количество не сторнированных начислений за период.     accruals_total_minor: Сумма не сторнированных начислений за период.     accruals_by_currency: Суммы начислений в разрезе валют.     rating_average: Средняя оценка преподавателя (все актуальные оценки).     ratings_count: Количество оценок преподавателя.  Notes:     Доступно администратору, директору/завучу своей области и самому     преподавателю (без чужих данных).  Examples:     >>> TeacherAnalyticsResponse(...)
///
/// Properties:
/// * [teacherId] 
/// * [period] 
/// * [lessonsTotal] 
/// * [lessonsHeld] 
/// * [teachingHours] 
/// * [activeGroupsTotal] 
/// * [attendance] 
/// * [accrualsCount] 
/// * [accrualsTotalMinor] 
/// * [accrualsByCurrency] 
/// * [ratingAverage] 
/// * [ratingsCount] 
@BuiltValue()
abstract class TeacherAnalyticsResponse implements Built<TeacherAnalyticsResponse, TeacherAnalyticsResponseBuilder> {
  @BuiltValueField(wireName: r'teacher_id')
  String get teacherId;

  @BuiltValueField(wireName: r'period')
  AnalyticsPeriodInfo get period;

  @BuiltValueField(wireName: r'lessons_total')
  int get lessonsTotal;

  @BuiltValueField(wireName: r'lessons_held')
  int get lessonsHeld;

  @BuiltValueField(wireName: r'teaching_hours')
  num get teachingHours;

  @BuiltValueField(wireName: r'active_groups_total')
  int get activeGroupsTotal;

  @BuiltValueField(wireName: r'attendance')
  AttendanceStats get attendance;

  @BuiltValueField(wireName: r'accruals_count')
  int get accrualsCount;

  @BuiltValueField(wireName: r'accruals_total_minor')
  int get accrualsTotalMinor;

  @BuiltValueField(wireName: r'accruals_by_currency')
  BuiltList<TeacherAccrualSummary> get accrualsByCurrency;

  @BuiltValueField(wireName: r'rating_average')
  num? get ratingAverage;

  @BuiltValueField(wireName: r'ratings_count')
  int get ratingsCount;

  TeacherAnalyticsResponse._();

  factory TeacherAnalyticsResponse([void updates(TeacherAnalyticsResponseBuilder b)]) = _$TeacherAnalyticsResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(TeacherAnalyticsResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<TeacherAnalyticsResponse> get serializer => _$TeacherAnalyticsResponseSerializer();
}

class _$TeacherAnalyticsResponseSerializer implements PrimitiveSerializer<TeacherAnalyticsResponse> {
  @override
  final Iterable<Type> types = const [TeacherAnalyticsResponse, _$TeacherAnalyticsResponse];

  @override
  final String wireName = r'TeacherAnalyticsResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    TeacherAnalyticsResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'teacher_id';
    yield serializers.serialize(
      object.teacherId,
      specifiedType: const FullType(String),
    );
    yield r'period';
    yield serializers.serialize(
      object.period,
      specifiedType: const FullType(AnalyticsPeriodInfo),
    );
    yield r'lessons_total';
    yield serializers.serialize(
      object.lessonsTotal,
      specifiedType: const FullType(int),
    );
    yield r'lessons_held';
    yield serializers.serialize(
      object.lessonsHeld,
      specifiedType: const FullType(int),
    );
    yield r'teaching_hours';
    yield serializers.serialize(
      object.teachingHours,
      specifiedType: const FullType(num),
    );
    yield r'active_groups_total';
    yield serializers.serialize(
      object.activeGroupsTotal,
      specifiedType: const FullType(int),
    );
    yield r'attendance';
    yield serializers.serialize(
      object.attendance,
      specifiedType: const FullType(AttendanceStats),
    );
    yield r'accruals_count';
    yield serializers.serialize(
      object.accrualsCount,
      specifiedType: const FullType(int),
    );
    yield r'accruals_total_minor';
    yield serializers.serialize(
      object.accrualsTotalMinor,
      specifiedType: const FullType(int),
    );
    yield r'accruals_by_currency';
    yield serializers.serialize(
      object.accrualsByCurrency,
      specifiedType: const FullType(BuiltList, [FullType(TeacherAccrualSummary)]),
    );
    yield r'rating_average';
    yield object.ratingAverage == null ? null : serializers.serialize(
      object.ratingAverage,
      specifiedType: const FullType.nullable(num),
    );
    yield r'ratings_count';
    yield serializers.serialize(
      object.ratingsCount,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    TeacherAnalyticsResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required TeacherAnalyticsResponseBuilder result,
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
        case r'period':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(AnalyticsPeriodInfo),
          ) as AnalyticsPeriodInfo;
          result.period.replace(valueDes);
          break;
        case r'lessons_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.lessonsTotal = valueDes;
          break;
        case r'lessons_held':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.lessonsHeld = valueDes;
          break;
        case r'teaching_hours':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(num),
          ) as num;
          result.teachingHours = valueDes;
          break;
        case r'active_groups_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.activeGroupsTotal = valueDes;
          break;
        case r'attendance':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(AttendanceStats),
          ) as AttendanceStats;
          result.attendance.replace(valueDes);
          break;
        case r'accruals_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.accrualsCount = valueDes;
          break;
        case r'accruals_total_minor':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.accrualsTotalMinor = valueDes;
          break;
        case r'accruals_by_currency':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(TeacherAccrualSummary)]),
          ) as BuiltList<TeacherAccrualSummary>;
          result.accrualsByCurrency.replace(valueDes);
          break;
        case r'rating_average':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(num),
          ) as num?;
          if (valueDes == null) continue;
          result.ratingAverage = valueDes;
          break;
        case r'ratings_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.ratingsCount = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  TeacherAnalyticsResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = TeacherAnalyticsResponseBuilder();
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

