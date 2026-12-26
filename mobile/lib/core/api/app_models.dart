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

  /// Восстанавливает профиль из JSON-словаря кэша.
  factory AppUser.fromJson(Map<String, dynamic> json) {
    return AppUser(
      id: json['id'] as String? ?? '',
      email: json['email'] as String? ?? '',
      role: json['role'] as String? ?? '',
      fullName: json['full_name'] as String? ?? '',
      locale: json['locale'] as String? ?? 'ru',
    );
  }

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

  /// Преобразует профиль в JSON-словарь для локального кэша.
  Map<String, dynamic> toJson() {
    return <String, dynamic>{
      'id': id,
      'email': email,
      'role': role,
      'full_name': fullName,
      'locale': locale,
    };
  }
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
  const MetaInfo({
    required this.apiVersion,
    required this.minAndroidVersion,
    required this.minIosVersion,
  });

  /// Версия API.
  final String apiVersion;

  /// Минимальная версия приложения для Android.
  final String minAndroidVersion;

  /// Минимальная версия приложения для iOS.
  final String minIosVersion;
}

/// Результат загрузки данных с признаком использования офлайн-кэша.
class CachedResult<T> {
  /// Создаёт результат загрузки.
  const CachedResult({required this.data, this.fromCache = false});

  /// Данные ответа или кэша.
  final T data;

  /// `true`, если данные взяты из локального офлайн-кэша.
  final bool fromCache;
}
