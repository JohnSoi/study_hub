/// Область видимости сервисов, сессии и настроек для экранов приложения.
library;

import 'package:flutter/widgets.dart';

import '../core/api/app_services.dart';
import '../core/session/auth_session.dart';
import '../core/settings/app_settings.dart';

/// Предоставляет экранам общие сервисы, сессию и настройки через контекст.
class StudyHubScope extends InheritedWidget {
  /// Создаёт область видимости приложения.
  const StudyHubScope({
    super.key,
    required this.session,
    required this.settings,
    required this.services,
    required super.child,
  });

  /// Контроллер сессии пользователя.
  final AuthSession session;

  /// Настройки темы и языка.
  final AppSettings settings;

  /// Репозитории данных приложения.
  final AppServices services;

  /// Возвращает ближайшую область видимости [StudyHubScope].
  static StudyHubScope of(BuildContext context) {
    final StudyHubScope? scope =
        context.dependOnInheritedWidgetOfExactType<StudyHubScope>();

    assert(scope != null, 'StudyHubScope not found in widget tree');

    return scope!;
  }

  @override
  bool updateShouldNotify(StudyHubScope oldWidget) {
    return session != oldWidget.session ||
        settings != oldWidget.settings ||
        services != oldWidget.services;
  }
}
