/// Репозиторий аналитики студента и преподавателя с офлайн-кэшем.
library;

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../storage/offline_cache.dart';
import 'api_client.dart';
import 'api_error.dart';
import 'app_models.dart';

/// Загружает агрегаты успеваемости и нагрузки с кэшированием.
class AnalyticsRepository {
  /// Создаёт репозиторий аналитики.
  AnalyticsRepository({
    required ApiClient apiClient,
    required OfflineCache cache,
  })  : _api = generated.AnalyticsApi(
            apiClient.dio, generated.standardSerializers),
        _cache = cache;

  final generated.AnalyticsApi _api;
  final OfflineCache _cache;

  /// Загружает отчёт по студенту за период с офлайн-кэшем.
  Future<CachedResult<generated.StudentAnalyticsResponse>> getStudentAnalytics({
    required String studentId,
    required generated.Date from,
    required generated.Date to,
    String? tz,
  }) async {
    final String key = 'analytics.student.$studentId';

    try {
      final response = await runApiCall(
        () =>
            _api.getStudentAnalyticsEndpointApiV1AnalyticsStudentsStudentIdGet(
          studentId: studentId,
          from: from,
          to: to,
          tz: tz,
        ),
      );
      final generated.StudentAnalyticsResponse report = response.data!;
      await _cache.writeModel<generated.StudentAnalyticsResponse>(
        key,
        report,
        const FullType(generated.StudentAnalyticsResponse),
      );

      return CachedResult<generated.StudentAnalyticsResponse>(data: report);
    } on ApiException catch (error) {
      if (!error.isTransportError) {
        rethrow;
      }

      final CachedValue<generated.StudentAnalyticsResponse> cached =
          await _cache.readModel<generated.StudentAnalyticsResponse>(
        key,
        const FullType(generated.StudentAnalyticsResponse),
      );

      if (!cached.found || cached.value == null) {
        rethrow;
      }

      return CachedResult<generated.StudentAnalyticsResponse>(
          data: cached.value!, fromCache: true);
    }
  }

  /// Загружает отчёт по преподавателю за период с офлайн-кэшем.
  Future<CachedResult<generated.TeacherAnalyticsResponse>> getTeacherAnalytics({
    required String teacherId,
    required generated.Date from,
    required generated.Date to,
    String? tz,
  }) async {
    final String key = 'analytics.teacher.$teacherId';

    try {
      final response = await runApiCall(
        () =>
            _api.getTeacherAnalyticsEndpointApiV1AnalyticsTeachersTeacherIdGet(
          teacherId: teacherId,
          from: from,
          to: to,
          tz: tz,
        ),
      );
      final generated.TeacherAnalyticsResponse report = response.data!;
      await _cache.writeModel<generated.TeacherAnalyticsResponse>(
        key,
        report,
        const FullType(generated.TeacherAnalyticsResponse),
      );

      return CachedResult<generated.TeacherAnalyticsResponse>(data: report);
    } on ApiException catch (error) {
      if (!error.isTransportError) {
        rethrow;
      }

      final CachedValue<generated.TeacherAnalyticsResponse> cached =
          await _cache.readModel<generated.TeacherAnalyticsResponse>(
        key,
        const FullType(generated.TeacherAnalyticsResponse),
      );

      if (!cached.found || cached.value == null) {
        rethrow;
      }

      return CachedResult<generated.TeacherAnalyticsResponse>(
          data: cached.value!, fromCache: true);
    }
  }
}
