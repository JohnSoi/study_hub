/// Доменные модели мобильного клиента StudyHub.
library;

/// Профиль аутентифицированного пользователя.
class AppUser {
  /// Создаёт профиль пользователя.
  const AppUser({
    required this.id,
    required this.email,
    required this.role,
    required this.fullName,
    required this.locale,
  });

  /// UUID пользователя.
  final String id;

  /// Email пользователя.
  final String email;

  /// Роль пользователя (`student`, `teacher`, `parent` и т. д.).
  final String role;

  /// Полное имя пользователя.
  final String fullName;

  /// Локаль пользователя (`ru` или `en`).
  final String locale;
}

/// Пара токенов аутентификации.
class TokenPair {
  /// Создаёт пару токенов.
  const TokenPair({required this.accessToken, required this.refreshToken});

  /// Access JWT, хранимый только в памяти.
  final String accessToken;

  /// Refresh JWT для защищённого хранилища.
  final String refreshToken;
}

/// Метаданные API и минимальные поддерживаемые версии приложения.
class MetaInfo {
  /// Создаёт метаданные API.
  const MetaInfo(
      {required this.apiVersion,
      required this.minAndroidVersion,
      required this.minIosVersion});

  /// Версия API.
  final String apiVersion;

  /// Минимальная версия приложения для Android.
  final String minAndroidVersion;

  /// Минимальная версия приложения для iOS.
  final String minIosVersion;
}
