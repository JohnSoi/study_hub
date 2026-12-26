/// Точка входа мобильного приложения StudyHub.
library;

import 'dart:async';

import 'package:flutter/widgets.dart';
import 'package:intl/date_symbol_data_local.dart';

import 'app/app.dart';
import 'core/api/api_client.dart';
import 'core/api/app_services.dart';
import 'core/api/auth_repository.dart';
import 'core/config/app_config.dart';
import 'core/push/push_notification_service.dart';
import 'core/push/push_token_provider.dart';
import 'core/session/auth_session.dart';
import 'core/settings/app_settings.dart';
import 'core/storage/key_value_storage.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await initializeDateFormatting();
  final KeyValueStorage storage = SecureKeyValueStorage();
  final AppSettings settings = AppSettings(storage: storage);
  await settings.load();
  final ApiClient apiClient = ApiClient();
  final AuthRepository repository = HttpAuthRepository(apiClient: apiClient);
  final AppServices services =
      AppServices.create(apiClient: apiClient, storage: storage);
  final PushTokenProvider pushTokenProvider = FcmPushTokenProvider();
  final AuthSession session = AuthSession(
    repository: repository,
    apiClient: apiClient,
    storage: storage,
    pushTokenProvider: pushTokenProvider,
    onLocalDataCleanup: services.cache.clearAll,
  );
  apiClient.acceptLanguageProvider = () => settings.localeCode;
  final PushNotificationService pushService = AppConfig.fcmEnabled
      ? FcmPushNotificationService()
      : const NoopPushNotificationService();
  unawaited(session.initialize());
  runApp(
    StudyHubApp(
      session: session,
      settings: settings,
      services: services,
      pushService: pushService,
    ),
  );
}
