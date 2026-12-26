/// Репозиторий расписания, календаря и занятий.
library;

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../storage/offline_cache.dart';
import 'api_client.dart';
import 'api_error.dart';
import 'app_models.dart';

/// Загружает календарь и занятия с офлайн-кэшем и управляет статусами занятий.
class ScheduleRepository {
  /// Создаёт репозиторий расписания.
  ScheduleRepository({
    required ApiClient apiClient,
    required OfflineCache cache,
  })  : _api =
            generated.ScheduleApi(apiClient.dio, generated.standardSerializers),
        _cache = cache;

  final generated.ScheduleApi _api;
  final OfflineCache _cache;

  /// Загружает события календаря за период с сохранением последнего ответа.
  ///
  /// При транспортной ошибке возвращает сохранённый кэш с признаком
  /// `fromCache = true`.
  Future<CachedResult<List<generated.CalendarEventResponse>>> getCalendar({
    required String cacheScope,
    required generated.Date from,
    required generated.Date to,
    String? tz,
  }) async {
    final String key = 'calendar.$cacheScope';

    try {
      final response = await runApiCall(
        () => _api.getUserCalendarApiV1CalendarGet(from: from, to: to, tz: tz),
      );
      final List<generated.CalendarEventResponse> events =
          response.data?.toList() ?? <generated.CalendarEventResponse>[];
      await _cache.writeModels<generated.CalendarEventResponse>(
        key,
        events,
        const FullType(generated.CalendarEventResponse),
      );

      return CachedResult<List<generated.CalendarEventResponse>>(data: events);
    } on ApiException catch (error) {
      if (!error.isTransportError) {
        rethrow;
      }

      final List<generated.CalendarEventResponse>? cached =
          await _cache.readModels<generated.CalendarEventResponse>(
        key,
        const FullType(generated.CalendarEventResponse),
      );

      if (cached == null) {
        rethrow;
      }

      return CachedResult<List<generated.CalendarEventResponse>>(
          data: cached, fromCache: true);
    }
  }

  /// Загружает все занятия группы.
  Future<List<generated.LessonResponse>> getGroupLessons(String groupId) async {
    final response = await runApiCall(
      () => _api.getGroupLessonsApiV1GroupsGroupIdLessonsGet(groupId: groupId),
    );

    return response.data?.toList() ?? <generated.LessonResponse>[];
  }

  /// Отмечает занятие проведённым.
  Future<generated.LessonResponse> markLessonHeld(String lessonId) async {
    final response = await runApiCall(
      () => _api.postMarkLessonHeldApiV1LessonsLessonIdHeldPost(
          lessonId: lessonId),
    );

    return response.data!;
  }

  /// Публикует онлайн-ссылку занятия.
  Future<generated.LessonResponse> publishMeetingLink({
    required String lessonId,
    required String meetingUrl,
  }) async {
    final generated.LessonMeetingLinkRequest request =
        generated.LessonMeetingLinkRequest(
      (generated.LessonMeetingLinkRequestBuilder builder) =>
          builder..meetingUrl = meetingUrl,
    );
    final response = await runApiCall(
      () => _api.putLessonMeetingLinkApiV1LessonsLessonIdMeetingLinkPut(
        lessonId: lessonId,
        lessonMeetingLinkRequest: request,
      ),
    );

    return response.data!;
  }
}
