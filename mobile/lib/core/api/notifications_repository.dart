/// Репозиторий ленты уведомлений и настроек каналов.
library;

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';
import 'enum_wire.dart';

/// Загружает уведомления и изменяет предпочтения каналов.
class NotificationsRepository {
  /// Создаёт репозиторий уведомлений.
  NotificationsRepository({required ApiClient apiClient})
      : _api = generated.NotificationsApi(
            apiClient.dio, generated.standardSerializers);

  final generated.NotificationsApi _api;

  /// Загружает последние уведомления пользователя.
  Future<List<generated.NotificationResponse>> getNotifications(
      {int limit = 50}) async {
    final response = await runApiCall(
      () => _api.getNotificationsApiV1NotificationsGet(limit: limit),
    );

    return response.data?.toList() ?? <generated.NotificationResponse>[];
  }

  /// Загружает сохранённые предпочтения каналов.
  Future<List<generated.NotificationPreferenceResponse>>
      getPreferences() async {
    final response = await runApiCall(
      () => _api.getNotificationPreferencesApiV1NotificationsPreferencesGet(),
    );

    return response.data?.toList() ??
        <generated.NotificationPreferenceResponse>[];
  }

  /// Включает или отключает канал для типа события.
  Future<List<generated.NotificationPreferenceResponse>> updatePreference({
    required String eventType,
    required String channel,
    required bool enabled,
  }) async {
    final generated.NotificationPreferenceItem item =
        generated.NotificationPreferenceItem(
      (generated.NotificationPreferenceItemBuilder builder) => builder
        ..eventType = eventType
        ..channel = enumFromWire<generated.NotificationChannel>(
          channel,
          const FullType(generated.NotificationChannel),
        )
        ..enabled = enabled,
    );
    final generated.NotificationPreferencesUpdateRequest request =
        generated.NotificationPreferencesUpdateRequest(
      (generated.NotificationPreferencesUpdateRequestBuilder builder) =>
          builder..items.replace(<generated.NotificationPreferenceItem>[item]),
    );
    final response = await runApiCall(
      () => _api.patchNotificationPreferencesApiV1NotificationsPreferencesPatch(
        notificationPreferencesUpdateRequest: request,
      ),
    );

    return response.data?.toList() ??
        <generated.NotificationPreferenceResponse>[];
  }
}
