/// Репозиторий аутентификации и регистрации устройства через сгенерированный API-клиент.
library;

import 'package:dio/dio.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import 'api_client.dart';
import 'api_error.dart';
import 'app_models.dart';

/// Контракт операций аутентификации, используемый контроллером.
abstract class AuthRepository {
  /// Загружает метаданные API и минимальные версии приложения.
  Future<MetaInfo> fetchMeta();

  /// Выполняет mobile-вход с регистрацией устройства.
  Future<TokenPair> login({
    required String email,
    required String password,
    required String deviceId,
    required String platform,
    required String appVersion,
    String? fcmToken,
  });

  /// Регистрирует нового студента.
  Future<void> register(
      {required String email,
      required String password,
      required String fullName});

  /// Обновляет пару токенов по refresh-токену и device_id.
  Future<TokenPair> refresh(
      {required String refreshToken, required String deviceId});

  /// Завершает сессию на backend.
  Future<void> logout({required String refreshToken, required String deviceId});

  /// Загружает профиль текущего пользователя по access-токену.
  Future<AppUser> fetchCurrentUser();

  /// Регистрирует устройство и необязательный FCM-токен.
  Future<void> registerDevice({
    required String deviceId,
    required String platform,
    required String appVersion,
    String? fcmToken,
  });
}

/// Реализация [AuthRepository] поверх сгенерированных `AuthApi`, `DevicesApi` и `MetaApi`.
class HttpAuthRepository implements AuthRepository {
  /// Создаёт репозиторий с общим Dio-клиентом и сериализаторами.
  HttpAuthRepository({required this.apiClient})
      : _authApi =
            generated.AuthApi(apiClient.dio, generated.standardSerializers),
        _devicesApi =
            generated.DevicesApi(apiClient.dio, generated.standardSerializers),
        _metaApi =
            generated.MetaApi(apiClient.dio, generated.standardSerializers);

  /// HTTP-клиент приложения.
  final ApiClient apiClient;

  final generated.AuthApi _authApi;
  final generated.DevicesApi _devicesApi;
  final generated.MetaApi _metaApi;

  @override
  Future<MetaInfo> fetchMeta() {
    return _run<MetaInfo>(() async {
      final Response<generated.MetaResponse> response =
          await _metaApi.getMetaApiV1MetaGet();
      final generated.MetaResponse data = response.data!;

      return MetaInfo(
        apiVersion: data.apiVersion,
        minAndroidVersion: data.minAppVersion.android,
        minIosVersion: data.minAppVersion.ios,
      );
    });
  }

  @override
  Future<TokenPair> login({
    required String email,
    required String password,
    required String deviceId,
    required String platform,
    required String appVersion,
    String? fcmToken,
  }) {
    return _run<TokenPair>(() async {
      final generated.LoginRequest payload = generated.LoginRequest(
        (generated.LoginRequestBuilder builder) => builder
          ..email = email
          ..password = password
          ..deviceId = deviceId
          ..platform = _platform(platform)
          ..appVersion = appVersion
          ..fcmToken = fcmToken,
      );
      final Response<generated.TokenResponse> response =
          await _authApi.loginApiV1AuthLoginPost(
        loginRequest: payload,
      );

      return _mapTokens(response.data!);
    });
  }

  @override
  Future<void> register({
    required String email,
    required String password,
    required String fullName,
  }) {
    return _run<void>(() async {
      final generated.RegisterRequest payload = generated.RegisterRequest(
        (generated.RegisterRequestBuilder builder) => builder
          ..email = email
          ..password = password
          ..fullName = fullName,
      );
      await _authApi.registerApiV1AuthRegisterPost(registerRequest: payload);
    });
  }

  @override
  Future<TokenPair> refresh(
      {required String refreshToken, required String deviceId}) {
    return _run<TokenPair>(() async {
      final generated.RefreshRequest payload = generated.RefreshRequest(
        (generated.RefreshRequestBuilder builder) => builder
          ..refreshToken = refreshToken
          ..deviceId = deviceId,
      );
      final Response<generated.TokenResponse> response =
          await _authApi.refreshApiV1AuthRefreshPost(
        refreshRequest: payload,
      );

      return _mapTokens(response.data!);
    });
  }

  @override
  Future<void> logout(
      {required String refreshToken, required String deviceId}) {
    return _run<void>(() async {
      final generated.RefreshRequest payload = generated.RefreshRequest(
        (generated.RefreshRequestBuilder builder) => builder
          ..refreshToken = refreshToken
          ..deviceId = deviceId,
      );
      await _authApi.logoutApiV1AuthLogoutPost(refreshRequest: payload);
    });
  }

  @override
  Future<AppUser> fetchCurrentUser() {
    return _run<AppUser>(() async {
      final Response<generated.UserResponse> response =
          await _authApi.getMeApiV1AuthMeGet();
      final generated.UserResponse user = response.data!;

      return AppUser(
        id: user.id,
        email: user.email,
        role: user.role.name,
        fullName: user.fullName,
        locale: user.locale.name,
      );
    });
  }

  @override
  Future<void> registerDevice({
    required String deviceId,
    required String platform,
    required String appVersion,
    String? fcmToken,
  }) {
    return _run<void>(() async {
      final generated.DeviceRegisterRequest payload =
          generated.DeviceRegisterRequest(
        (generated.DeviceRegisterRequestBuilder builder) => builder
          ..deviceId = deviceId
          ..platform = _platform(platform)
          ..appVersion = appVersion
          ..fcmToken = fcmToken,
      );
      await _devicesApi.postDeviceApiV1DevicesPost(
          deviceRegisterRequest: payload);
    });
  }

  TokenPair _mapTokens(generated.TokenResponse data) {
    final String? refreshToken = data.refreshToken;

    if (refreshToken == null || refreshToken.isEmpty) {
      throw const ApiException(code: 'invalid_response');
    }

    return TokenPair(
      accessToken: data.accessToken,
      refreshToken: refreshToken,
    );
  }

  generated.DevicePlatform _platform(String platform) {
    switch (platform) {
      case 'android':
        return generated.DevicePlatform.android;
      case 'ios':
        return generated.DevicePlatform.ios;
      default:
        return generated.DevicePlatform.web;
    }
  }

  Future<T> _run<T>(Future<T> Function() action) async {
    try {
      return await action();
    } on DioException catch (error) {
      throw ApiException.fromDio(error);
    } on ApiException {
      rethrow;
    } catch (_) {
      throw const ApiException(code: 'unknown_error');
    }
  }
}
