/// Набор репозиториев данных приложения и общий офлайн-кэш.
library;

import '../storage/key_value_storage.dart';
import '../storage/offline_cache.dart';
import 'analytics_repository.dart';
import 'api_client.dart';
import 'attendance_repository.dart';
import 'billing_repository.dart';
import 'feedback_repository.dart';
import 'groups_repository.dart';
import 'guardians_repository.dart';
import 'learning_repository.dart';
import 'notifications_repository.dart';
import 'schedule_repository.dart';

/// Содержит все репозитории данных и офлайн-кэш пользователя.
class AppServices {
  /// Создаёт набор репозиториев из готовых экземпляров.
  AppServices({
    required this.cache,
    required this.schedule,
    required this.learning,
    required this.attendance,
    required this.billing,
    required this.feedback,
    required this.notifications,
    required this.guardians,
    required this.groups,
    required this.analytics,
  });

  /// Создаёт репозитории поверх HTTP-клиента и локального хранилища.
  factory AppServices.create({
    required ApiClient apiClient,
    required KeyValueStorage storage,
  }) {
    final OfflineCache cache = OfflineCache(storage: storage);

    return AppServices(
      cache: cache,
      schedule: ScheduleRepository(apiClient: apiClient, cache: cache),
      learning: LearningRepository(apiClient: apiClient, cache: cache),
      attendance: AttendanceRepository(apiClient: apiClient),
      billing: BillingRepository(apiClient: apiClient),
      feedback: FeedbackRepository(apiClient: apiClient),
      notifications: NotificationsRepository(apiClient: apiClient),
      guardians: GuardiansRepository(apiClient: apiClient),
      groups: GroupsRepository(apiClient: apiClient),
      analytics: AnalyticsRepository(apiClient: apiClient, cache: cache),
    );
  }

  /// Общий офлайн-кэш приложения.
  final OfflineCache cache;

  /// Репозиторий расписания и занятий.
  final ScheduleRepository schedule;

  /// Репозиторий учебного контента.
  final LearningRepository learning;

  /// Репозиторий посещаемости и отработок.
  final AttendanceRepository attendance;

  /// Репозиторий финансов.
  final BillingRepository billing;

  /// Репозиторий отзывов и оценок.
  final FeedbackRepository feedback;

  /// Репозиторий уведомлений.
  final NotificationsRepository notifications;

  /// Репозиторий связей с подопечными.
  final GuardiansRepository guardians;

  /// Репозиторий групп.
  final GroupsRepository groups;

  /// Репозиторий аналитики.
  final AnalyticsRepository analytics;
}
