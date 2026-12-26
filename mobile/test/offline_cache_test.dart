/// Тесты офлайн-кэша моделей API, репозиториев и восстановления сессии.
library;

import 'dart:convert';

import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;
import 'package:studyhub_mobile/core/api/analytics_repository.dart';
import 'package:studyhub_mobile/core/api/api_client.dart';
import 'package:studyhub_mobile/core/api/api_error.dart';
import 'package:studyhub_mobile/core/api/app_models.dart';
import 'package:studyhub_mobile/core/api/schedule_repository.dart';
import 'package:studyhub_mobile/core/consts.dart';
import 'package:studyhub_mobile/core/session/auth_session.dart';
import 'package:studyhub_mobile/core/storage/offline_cache.dart';

import 'support/fakes.dart';

class _NetworkErrorAdapter implements HttpClientAdapter {
  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<List<int>>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    throw DioException(
      requestOptions: options,
      type: DioExceptionType.connectionError,
      message: 'offline',
    );
  }

  @override
  void close({bool force = false}) {}
}

generated.CalendarEventResponse _calendarEvent(String id) {
  return generated.CalendarEventResponse(
    (generated.CalendarEventResponseBuilder builder) => builder
      ..id = id
      ..groupId = 'group-1'
      ..groupTitle = 'Group A'
      ..courseId = 'course-1'
      ..courseTitle = 'Algebra'
      ..planItemId = 'plan-1'
      ..topicTitle = 'Fractions'
      ..branchId = 'branch-1'
      ..branchName = 'Main'
      ..startsAt = DateTime.utc(2027, 1, 10, 15)
      ..endsAt = DateTime.utc(2027, 1, 10, 16)
      ..timezone = 'Europe/Moscow'
      ..format = 'offline'
      ..location = 'Room 1'
      ..meetingUrl = null
      ..status = generated.LessonStatus.planned
      ..isRescheduled = false
      ..cancellationReason = null,
  );
}

generated.StudentAnalyticsResponse _analytics(String studentId) {
  return generated.StudentAnalyticsResponse(
    (generated.StudentAnalyticsResponseBuilder builder) => builder
      ..studentId = studentId
      ..period = generated.AnalyticsPeriodInfo(
        (generated.AnalyticsPeriodInfoBuilder info) => info
          ..fromDate = generated.Date(2027, 1, 1)
          ..toDate = generated.Date(2027, 1, 31)
          ..timezone = 'UTC',
      ).toBuilder()
      ..attendance = generated.AttendanceStats(
        (generated.AttendanceStatsBuilder stats) => stats
          ..totalMarks = 10
          ..present = 7
          ..late_ = 1
          ..absent = 2
          ..excused = 1
          ..makeupAttended = 0
          ..attended = 7
          ..attendanceRatePercent = 70,
      ).toBuilder()
      ..submissions = generated.SubmissionStats(
        (generated.SubmissionStatsBuilder stats) => stats
          ..submissionsTotal = 4
          ..gradedTotal = 3
          ..lateTotal = 1
          ..averageScorePercent = 82.5,
      ).toBuilder()
      ..quizzes = generated.QuizStats(
        (generated.QuizStatsBuilder stats) => stats
          ..attemptsTotal = 2
          ..completedTotal = 2
          ..passedTotal = 1
          ..averageScorePercent = 75,
      ).toBuilder()
      ..ratings = generated.StudentRatingStats(
        (generated.StudentRatingStatsBuilder stats) => stats
          ..ratingsGivenCount = 1
          ..averageRatingGiven = 5,
      ).toBuilder()
      ..subscriptions.replace(<generated.SubscriptionResponse>[])
      ..activeSubscriptionsCount = 1
      ..lessonsRemainingTotal = 4
      ..groupHistory.replace(<generated.StudentEnrollmentItem>[])
      ..transfersCount = 0,
  );
}

void main() {
  group('OfflineCache', () {
    test('сохраняет и читает список моделей built_value', () async {
      final InMemoryKeyValueStorage storage = InMemoryKeyValueStorage();
      final OfflineCache cache = OfflineCache(storage: storage);
      final generated.CalendarEventResponse event = _calendarEvent('lesson-1');

      await cache.writeModels<generated.CalendarEventResponse>(
        'calendar.user-1',
        <generated.CalendarEventResponse>[event],
        const FullType(generated.CalendarEventResponse),
      );
      final List<generated.CalendarEventResponse>? restored =
          await cache.readModels<generated.CalendarEventResponse>(
        'calendar.user-1',
        const FullType(generated.CalendarEventResponse),
      );

      expect(restored, isNotNull);
      expect(restored!.single.id, 'lesson-1');
      expect(restored.single.courseTitle, 'Algebra');
      expect(restored.single.startsAt, DateTime.utc(2027, 1, 10, 15));
    });

    test('различает отсутствие модели и закэшированный null', () async {
      final OfflineCache cache =
          OfflineCache(storage: InMemoryKeyValueStorage());

      final CachedValue<generated.SubmissionResponse> missing =
          await cache.readModel<generated.SubmissionResponse>(
        'submission.missing',
        const FullType(generated.SubmissionResponse),
      );
      expect(missing.found, isFalse);

      await cache.writeModel<generated.SubmissionResponse>(
        'submission.null',
        null,
        const FullType(generated.SubmissionResponse),
      );
      final CachedValue<generated.SubmissionResponse> cachedNull =
          await cache.readModel<generated.SubmissionResponse>(
        'submission.null',
        const FullType(generated.SubmissionResponse),
      );
      expect(cachedNull.found, isTrue);
      expect(cachedNull.value, isNull);
    });

    test('clearAll удаляет сохранённые записи', () async {
      final OfflineCache cache =
          OfflineCache(storage: InMemoryKeyValueStorage());
      await cache.writeModels<generated.CalendarEventResponse>(
        'calendar.user-1',
        <generated.CalendarEventResponse>[_calendarEvent('lesson-1')],
        const FullType(generated.CalendarEventResponse),
      );

      await cache.clearAll();

      final List<generated.CalendarEventResponse>? restored =
          await cache.readModels<generated.CalendarEventResponse>(
        'calendar.user-1',
        const FullType(generated.CalendarEventResponse),
      );
      expect(restored, isNull);
    });
  });

  group('репозитории с офлайн-кэшем', () {
    test('ScheduleRepository возвращает кэш календаря при сетевой ошибке',
        () async {
      final InMemoryKeyValueStorage storage = InMemoryKeyValueStorage();
      final OfflineCache cache = OfflineCache(storage: storage);
      final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
      apiClient.dio.httpClientAdapter = _NetworkErrorAdapter();
      final ScheduleRepository repository =
          ScheduleRepository(apiClient: apiClient, cache: cache);

      await cache.writeModels<generated.CalendarEventResponse>(
        'calendar.user-1',
        <generated.CalendarEventResponse>[_calendarEvent('cached-lesson')],
        const FullType(generated.CalendarEventResponse),
      );

      final CachedResult<List<generated.CalendarEventResponse>> result =
          await repository.getCalendar(
        cacheScope: 'user-1',
        from: generated.Date(2027, 1, 1),
        to: generated.Date(2027, 1, 31),
      );

      expect(result.fromCache, isTrue);
      expect(result.data.single.id, 'cached-lesson');
    });

    test('AnalyticsRepository возвращает кэш оценок при сетевой ошибке',
        () async {
      final InMemoryKeyValueStorage storage = InMemoryKeyValueStorage();
      final OfflineCache cache = OfflineCache(storage: storage);
      final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
      apiClient.dio.httpClientAdapter = _NetworkErrorAdapter();
      final AnalyticsRepository repository =
          AnalyticsRepository(apiClient: apiClient, cache: cache);

      await cache.writeModel<generated.StudentAnalyticsResponse>(
        'analytics.student.student-1',
        _analytics('student-1'),
        const FullType(generated.StudentAnalyticsResponse),
      );

      final CachedResult<generated.StudentAnalyticsResponse> result =
          await repository.getStudentAnalytics(
        studentId: 'student-1',
        from: generated.Date(2027, 1, 1),
        to: generated.Date(2027, 1, 31),
      );

      expect(result.fromCache, isTrue);
      expect(result.data.studentId, 'student-1');
      expect(result.data.attendance.attendanceRatePercent, 70);
      expect(result.data.submissions.averageScorePercent, 82.5);
    });

    test('AnalyticsRepository пробрасывает ошибку без кэша', () async {
      final OfflineCache cache =
          OfflineCache(storage: InMemoryKeyValueStorage());
      final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
      apiClient.dio.httpClientAdapter = _NetworkErrorAdapter();
      final AnalyticsRepository repository =
          AnalyticsRepository(apiClient: apiClient, cache: cache);

      await expectLater(
        repository.getStudentAnalytics(
          studentId: 'student-1',
          from: generated.Date(2027, 1, 1),
          to: generated.Date(2027, 1, 31),
        ),
        throwsA(isA<ApiException>()),
      );
    });
  });

  group('AuthSession офлайн', () {
    test('восстанавливает кэшированный профиль при сетевой ошибке refresh',
        () async {
      final AppUser cachedUser = const AppUser(
        id: 'student-1',
        email: 'cached@example.com',
        role: 'student',
        fullName: 'Cached Student',
        locale: 'ru',
      );
      final InMemoryKeyValueStorage storage =
          InMemoryKeyValueStorage(<String, String>{
        refreshTokenStorageKey: 'refresh-token',
        deviceIdStorageKey: 'device-1',
        userProfileStorageKey: jsonEncode(cachedUser.toJson()),
      });
      final FakeAuthRepository repository = FakeAuthRepository();
      repository.refreshError = const ApiException(code: 'network_error');
      final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
      final FakePushTokenProvider push = FakePushTokenProvider();
      int cleanupCalls = 0;
      final AuthSession session = AuthSession(
        repository: repository,
        apiClient: apiClient,
        storage: storage,
        pushTokenProvider: push,
        onLocalDataCleanup: () async {
          cleanupCalls += 1;
        },
      );

      await session.initialize();

      expect(session.status, AuthStatus.authenticated);
      expect(session.user?.fullName, 'Cached Student');
      expect(session.sessionExpired, isFalse);
      expect(storage.values[refreshTokenStorageKey], 'refresh-token');

      await session.logout();
      expect(cleanupCalls, 1);
      expect(storage.values.containsKey(userProfileStorageKey), isFalse);
      expect(storage.values.containsKey(refreshTokenStorageKey), isFalse);
    });

    test('без кэшированного профиля при сетевой ошибке переходит на вход',
        () async {
      final InMemoryKeyValueStorage storage =
          InMemoryKeyValueStorage(<String, String>{
        refreshTokenStorageKey: 'refresh-token',
        deviceIdStorageKey: 'device-1',
      });
      final FakeAuthRepository repository = FakeAuthRepository();
      repository.refreshError = const ApiException(code: 'network_error');
      final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
      final AuthSession session = AuthSession(
        repository: repository,
        apiClient: apiClient,
        storage: storage,
        pushTokenProvider: FakePushTokenProvider(),
      );

      await session.initialize();

      expect(session.status, AuthStatus.unauthenticated);
      expect(session.user, isNull);
      expect(storage.values[refreshTokenStorageKey], 'refresh-token');
    });
  });
}
