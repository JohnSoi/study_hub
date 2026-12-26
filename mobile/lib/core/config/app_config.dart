/// Конфигурация мобильного приложения StudyHub.
library;

import 'package:flutter/foundation.dart';

/// Конфигурация окружения и параметров сборки приложения.
class AppConfig {
  /// Версия приложения, передаваемая в заголовке `X-App-Version`.
  static const String appVersion =
      String.fromEnvironment('APP_VERSION', defaultValue: '1.0.0');

  /// Признак включения Firebase Cloud Messaging (по умолчанию выключен).
  static const bool fcmEnabled =
      bool.fromEnvironment('FCM_ENABLED', defaultValue: false);

  /// Базовый URL API без суффикса `/api/v1` (пути добавляет сгенерированный клиент).
  static String get apiBaseUrl {
    const String defined =
        String.fromEnvironment('API_BASE_URL', defaultValue: '');

    if (defined.isNotEmpty) {
      return defined;
    }

    if (!kIsWeb && defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8080';
    }

    return 'http://localhost:8080';
  }

  /// Платформа устройства для mobile-входа и регистрации устройства.
  static String get platformName {
    if (kIsWeb) {
      return 'web';
    }

    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        return 'android';
      case TargetPlatform.iOS:
        return 'ios';
      default:
        return 'web';
    }
  }
}
