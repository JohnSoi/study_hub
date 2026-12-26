/// Тестовые двойники хранилища, репозитория и push-провайдера.
library;

import 'dart:async';

import 'package:studyhub_mobile/core/api/api_error.dart';
import 'package:studyhub_mobile/core/api/app_models.dart';
import 'package:studyhub_mobile/core/api/auth_repository.dart';
import 'package:studyhub_mobile/core/push/push_token_provider.dart';
import 'package:studyhub_mobile/core/storage/key_value_storage.dart';

/// Хранилище ключ-значение в памяти для тестов.
class InMemoryKeyValueStorage implements KeyValueStorage {
  /// Создаёт пустое хранилище или копию переданных значений.
  InMemoryKeyValueStorage([Map<String, String>? initial])
      : values = <String, String>{...?initial};

  /// Текущие сохранённые значения.
  final Map<String, String> values;

  @override
  Future<String?> read(String key) async => values[key];

  @override
  Future<void> write(String key, String value) async {
    values[key] = value;
  }

  @override
  Future<void> delete(String key) async {
    values.remove(key);
  }
}

/// Настраиваемый двойник [AuthRepository] для модульных и widget-тестов.
class FakeAuthRepository implements AuthRepository {
  /// Метаданные API, возвращаемые по умолчанию.
  MetaInfo meta = const MetaInfo(
    apiVersion: 'v1',
    minAndroidVersion: '0.1.0',
    minIosVersion: '0.1.0',
  );

  /// Ошибка загрузки метаданных или `null`.
  Object? metaError;

  /// Пара токенов, возвращаемая при входе.
  TokenPair loginTokens = const TokenPair(
    accessToken: 'access-token',
    refreshToken: 'refresh-token',
  );

  /// Пара токенов, возвращаемая при обновлении и восстановлении сессии.
  TokenPair refreshTokens = const TokenPair(
    accessToken: 'restored-access-token',
    refreshToken: 'rotated-refresh-token',
  );

  /// Профиль текущего пользователя.
  AppUser user = const AppUser(
    id: 'user-1',
    email: 'student@example.com',
    role: 'student',
    fullName: 'Test Student',
    locale: 'ru',
  );

  /// Ошибка входа или `null`.
  Object? loginError;

  /// Ошибка регистрации или `null`.
  Object? registerError;

  /// Ошибка обновления токенов или `null`.
  Object? refreshError;

  /// Ошибка выхода или `null`.
  Object? logoutError;

  /// Ошибка загрузки профиля или `null`.
  Object? currentUserError;

  /// Ошибка регистрации устройства или `null`.
  Object? deviceError;

  /// Число вызовов `fetchMeta`.
  int metaCalls = 0;

  /// Число вызовов `login`.
  int loginCalls = 0;

  /// Число вызовов `register`.
  int registerCalls = 0;

  /// Число вызовов `refresh`.
  int refreshCalls = 0;

  /// Число вызовов `logout`.
  int logoutCalls = 0;

  /// Число вызовов `registerDevice`.
  int registerDeviceCalls = 0;

  /// Последний переданный email при входе.
  String? lastLoginEmail;

  /// Последний переданный пароль при входе.
  String? lastLoginPassword;

  /// Последний переданный `device_id` при входе.
  String? lastLoginDeviceId;

  /// Последняя переданная платформа при входе.
  String? lastLoginPlatform;

  /// Последняя переданная версия приложения при входе.
  String? lastLoginAppVersion;

  /// Последний переданный FCM-токен при входе.
  String? lastLoginFcmToken;

  /// Последний переданный refresh-токен.
  String? lastRefreshToken;

  /// Последний переданный `device_id` при обновлении.
  String? lastRefreshDeviceId;

  /// Последний переданный refresh-токен при выходе.
  String? lastLogoutRefreshToken;

  /// Список вызовов регистрации устройств.
  final List<Map<String, String?>> deviceRegistrations =
      <Map<String, String?>>[];

  @override
  Future<MetaInfo> fetchMeta() async {
    metaCalls += 1;

    if (metaError != null) {
      throw metaError!;
    }

    return meta;
  }

  @override
  Future<TokenPair> login({
    required String email,
    required String password,
    required String deviceId,
    required String platform,
    required String appVersion,
    String? fcmToken,
  }) async {
    loginCalls += 1;
    lastLoginEmail = email;
    lastLoginPassword = password;
    lastLoginDeviceId = deviceId;
    lastLoginPlatform = platform;
    lastLoginAppVersion = appVersion;
    lastLoginFcmToken = fcmToken;

    if (loginError != null) {
      throw loginError!;
    }

    return loginTokens;
  }

  @override
  Future<void> register({
    required String email,
    required String password,
    required String fullName,
  }) async {
    registerCalls += 1;

    if (registerError != null) {
      throw registerError!;
    }

    user = AppUser(
      id: user.id,
      email: email,
      role: user.role,
      fullName: fullName,
      locale: user.locale,
    );
  }

  @override
  Future<TokenPair> refresh({
    required String refreshToken,
    required String deviceId,
  }) async {
    refreshCalls += 1;
    lastRefreshToken = refreshToken;
    lastRefreshDeviceId = deviceId;

    if (refreshError != null) {
      throw refreshError!;
    }

    return refreshTokens;
  }

  @override
  Future<void> logout({
    required String refreshToken,
    required String deviceId,
  }) async {
    logoutCalls += 1;
    lastLogoutRefreshToken = refreshToken;

    if (logoutError != null) {
      throw logoutError!;
    }
  }

  @override
  Future<AppUser> fetchCurrentUser() async {
    if (currentUserError != null) {
      throw currentUserError!;
    }

    return user;
  }

  @override
  Future<void> registerDevice({
    required String deviceId,
    required String platform,
    required String appVersion,
    String? fcmToken,
  }) async {
    registerDeviceCalls += 1;
    deviceRegistrations.add(<String, String?>{
      'device_id': deviceId,
      'platform': platform,
      'app_version': appVersion,
      'fcm_token': fcmToken,
    });

    if (deviceError != null) {
      throw deviceError!;
    }
  }
}

/// Двойник [PushTokenProvider] с управляемым токеном и потоком обновлений.
class FakePushTokenProvider implements PushTokenProvider {
  /// Создаёт провайдер с необязательным начальным токеном.
  FakePushTokenProvider({this.token});

  /// Текущий FCM-токен или `null`.
  String? token;

  /// Контроллер потока обновлений токена.
  final StreamController<String> tokenController =
      StreamController<String>.broadcast();

  @override
  Future<String?> getToken() async => token;

  @override
  Stream<String> get onTokenRefresh => tokenController.stream;
}

/// Создаёт ошибку API с кодом и необязательным статусом.
ApiException apiError(String code, {int? statusCode}) {
  return ApiException(code: code, statusCode: statusCode);
}
