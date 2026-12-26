/// Получение FCM-токена для регистрации устройства в StudyHub.
library;

import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';

import '../config/app_config.dart';

/// Контракт поставщика push-токена устройства.
abstract class PushTokenProvider {
  /// Запрашивает разрешение и возвращает текущий FCM-токен или `null`.
  Future<String?> getToken();

  /// Поток обновлений FCM-токена; пустой, если push выключен.
  Stream<String> get onTokenRefresh;
}

/// Поставщик-заглушка без push-уведомлений.
class NoopPushTokenProvider implements PushTokenProvider {
  /// Создаёт пустой поставщик push-токена.
  const NoopPushTokenProvider();

  @override
  Future<String?> getToken() async => null;

  @override
  Stream<String> get onTokenRefresh => const Stream<String>.empty();
}

/// Поставщик FCM-токена через `firebase_messaging`.
///
/// При выключенном флаге [AppConfig.fcmEnabled] и при ошибках инициализации
/// Firebase возвращает `null` и пустой поток, не блокируя вход в приложение.
class FcmPushTokenProvider implements PushTokenProvider {
  /// Создаёт поставщик FCM-токена.
  FcmPushTokenProvider();

  bool _initialized = false;

  Future<bool> _ensureInitialized() async {
    if (!AppConfig.fcmEnabled) {
      return false;
    }

    if (_initialized) {
      return true;
    }

    try {
      if (Firebase.apps.isEmpty) {
        await Firebase.initializeApp();
      }

      final NotificationSettings settings =
          await FirebaseMessaging.instance.requestPermission();

      if (settings.authorizationStatus == AuthorizationStatus.denied) {
        return false;
      }

      _initialized = true;
      return true;
    } catch (_) {
      return false;
    }
  }

  @override
  Future<String?> getToken() async {
    try {
      final bool ready = await _ensureInitialized();

      if (!ready) {
        return null;
      }

      // ignore: deprecated_member_use
      return await FirebaseMessaging.instance.getToken();
    } catch (_) {
      return null;
    }
  }

  @override
  Stream<String> get onTokenRefresh {
    if (!AppConfig.fcmEnabled || !_initialized) {
      return const Stream<String>.empty();
    }

    try {
      // Backend ожидает FCM registration token, поэтому используем legacy API.
      // ignore: deprecated_member_use
      return FirebaseMessaging.instance.onTokenRefresh;
    } catch (_) {
      return const Stream<String>.empty();
    }
  }
}
