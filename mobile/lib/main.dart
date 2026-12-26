/// Точка входа мобильного приложения StudyHub.
library;

import 'dart:async';

import 'package:flutter/widgets.dart';

import 'app/app.dart';
import 'core/api/api_client.dart';
import 'core/api/auth_repository.dart';
import 'core/push/push_token_provider.dart';
import 'core/session/auth_session.dart';
import 'core/settings/app_settings.dart';
import 'core/storage/key_value_storage.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final KeyValueStorage storage = SecureKeyValueStorage();
  final AppSettings settings = AppSettings(storage: storage);
  await settings.load();
  final ApiClient apiClient = ApiClient();
  final AuthRepository repository = HttpAuthRepository(apiClient: apiClient);
  final PushTokenProvider pushTokenProvider = FcmPushTokenProvider();
  final AuthSession session = AuthSession(
    repository: repository,
    apiClient: apiClient,
    storage: storage,
    pushTokenProvider: pushTokenProvider,
  );
  apiClient.acceptLanguageProvider = () => settings.localeCode;
  unawaited(session.initialize());
  runApp(
    StudyHubApp(
      session: session,
      settings: settings,
    ),
  );
}
