//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/subscription_response.dart';
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/student_rating_stats.dart';
import 'package:studyhub_api/src/model/quiz_stats.dart';
import 'package:studyhub_api/src/model/submission_stats.dart';
import 'package:studyhub_api/src/model/attendance_stats.dart';
import 'package:studyhub_api/src/model/analytics_period_info.dart';
import 'package:studyhub_api/src/model/student_enrollment_item.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'student_analytics_response.g.dart';

/// Отчёт по студенту за период.  Attributes:     student_id: UUID студента.     period: Параметры периода отчёта.     attendance: Посещаемость занятий студента за период.     submissions: Сдачи заданий студента за период.     quizzes: Попытки тестов студента за период.     ratings: Оценки преподавателей, выставленные студентом за период.     subscriptions: Все абонементы студента.     active_subscriptions_count: Количество активных абонементов.     lessons_remaining_total: Суммарный остаток занятий по активным абонементам.     group_history: История записей студента в группы (включая переводы).     transfers_count: Количество записей в статусе `transferred`.  Notes:     Доступно администратору/директору видимого студента, самому студенту и     его подтверждённому родителю. Преподаватели и менеджеры получают `403`.  Examples:     >>> StudentAnalyticsResponse(...)
///
/// Properties:
/// * [studentId] 
/// * [period] 
/// * [attendance] 
/// * [submissions] 
/// * [quizzes] 
/// * [ratings] 
/// * [subscriptions] 
/// * [activeSubscriptionsCount] 
/// * [lessonsRemainingTotal] 
/// * [groupHistory] 
/// * [transfersCount] 
@BuiltValue()
abstract class StudentAnalyticsResponse implements Built<StudentAnalyticsResponse, StudentAnalyticsResponseBuilder> {
  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'period')
  AnalyticsPeriodInfo get period;

  @BuiltValueField(wireName: r'attendance')
  AttendanceStats get attendance;

  @BuiltValueField(wireName: r'submissions')
  SubmissionStats get submissions;

  @BuiltValueField(wireName: r'quizzes')
  QuizStats get quizzes;

  @BuiltValueField(wireName: r'ratings')
  StudentRatingStats get ratings;

  @BuiltValueField(wireName: r'subscriptions')
  BuiltList<SubscriptionResponse> get subscriptions;

  @BuiltValueField(wireName: r'active_subscriptions_count')
  int get activeSubscriptionsCount;

  @BuiltValueField(wireName: r'lessons_remaining_total')
  int get lessonsRemainingTotal;

  @BuiltValueField(wireName: r'group_history')
  BuiltList<StudentEnrollmentItem> get groupHistory;

  @BuiltValueField(wireName: r'transfers_count')
  int get transfersCount;

  StudentAnalyticsResponse._();

  factory StudentAnalyticsResponse([void updates(StudentAnalyticsResponseBuilder b)]) = _$StudentAnalyticsResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(StudentAnalyticsResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<StudentAnalyticsResponse> get serializer => _$StudentAnalyticsResponseSerializer();
}

class _$StudentAnalyticsResponseSerializer implements PrimitiveSerializer<StudentAnalyticsResponse> {
  @override
  final Iterable<Type> types = const [StudentAnalyticsResponse, _$StudentAnalyticsResponse];

  @override
  final String wireName = r'StudentAnalyticsResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    StudentAnalyticsResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'period';
    yield serializers.serialize(
      object.period,
      specifiedType: const FullType(AnalyticsPeriodInfo),
    );
    yield r'attendance';
    yield serializers.serialize(
      object.attendance,
      specifiedType: const FullType(AttendanceStats),
    );
    yield r'submissions';
    yield serializers.serialize(
      object.submissions,
      specifiedType: const FullType(SubmissionStats),
    );
    yield r'quizzes';
    yield serializers.serialize(
      object.quizzes,
      specifiedType: const FullType(QuizStats),
    );
    yield r'ratings';
    yield serializers.serialize(
      object.ratings,
      specifiedType: const FullType(StudentRatingStats),
    );
    yield r'subscriptions';
    yield serializers.serialize(
      object.subscriptions,
      specifiedType: const FullType(BuiltList, [FullType(SubscriptionResponse)]),
    );
    yield r'active_subscriptions_count';
    yield serializers.serialize(
      object.activeSubscriptionsCount,
      specifiedType: const FullType(int),
    );
    yield r'lessons_remaining_total';
    yield serializers.serialize(
      object.lessonsRemainingTotal,
      specifiedType: const FullType(int),
    );
    yield r'group_history';
    yield serializers.serialize(
      object.groupHistory,
      specifiedType: const FullType(BuiltList, [FullType(StudentEnrollmentItem)]),
    );
    yield r'transfers_count';
    yield serializers.serialize(
      object.transfersCount,
      specifiedType: const FullType(int),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    StudentAnalyticsResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required StudentAnalyticsResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'student_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentId = valueDes;
          break;
        case r'period':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(AnalyticsPeriodInfo),
          ) as AnalyticsPeriodInfo;
          result.period.replace(valueDes);
          break;
        case r'attendance':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(AttendanceStats),
          ) as AttendanceStats;
          result.attendance.replace(valueDes);
          break;
        case r'submissions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(SubmissionStats),
          ) as SubmissionStats;
          result.submissions.replace(valueDes);
          break;
        case r'quizzes':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(QuizStats),
          ) as QuizStats;
          result.quizzes.replace(valueDes);
          break;
        case r'ratings':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(StudentRatingStats),
          ) as StudentRatingStats;
          result.ratings.replace(valueDes);
          break;
        case r'subscriptions':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(SubscriptionResponse)]),
          ) as BuiltList<SubscriptionResponse>;
          result.subscriptions.replace(valueDes);
          break;
        case r'active_subscriptions_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.activeSubscriptionsCount = valueDes;
          break;
        case r'lessons_remaining_total':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.lessonsRemainingTotal = valueDes;
          break;
        case r'group_history':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(StudentEnrollmentItem)]),
          ) as BuiltList<StudentEnrollmentItem>;
          result.groupHistory.replace(valueDes);
          break;
        case r'transfers_count':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.transfersCount = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  StudentAnalyticsResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = StudentAnalyticsResponseBuilder();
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

