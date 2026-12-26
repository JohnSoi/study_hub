/// Dio-клиент StudyHub с access-токеном в памяти и single-flight refresh.
library;

import 'dart:async';

import 'package:dio/dio.dart';

import '../config/app_config.dart';
import '../consts.dart';

/// Обработчик запроса обновления access-токена.
typedef RefreshTokenCallback = Future<String?> Function();

/// Обработчик истечения сессии после неудачного обновления токена.
typedef SessionExpiredCallback = void Function();

/// HTTP-клиент с авторизацией, заголовком версии и обновлением токена на `401`.
class ApiClient {
  /// Создаёт клиент с базовым URL и настройками таймаутов.
  ApiClient({String? baseUrl, String appVersion = AppConfig.appVersion})
      : dio = Dio(
          BaseOptions(
            baseUrl: baseUrl ?? AppConfig.apiBaseUrl,
            connectTimeout: apiConnectTimeout,
            receiveTimeout: apiReceiveTimeout,
            headers: <String, dynamic>{'X-App-Version': appVersion},
          ),
        ) {
    _configureInterceptors();
  }

  /// Экземпляр Dio, используемый сгенерированными API-классами.
  final Dio dio;

  String? _accessToken;
  Future<String?>? _refreshFuture;
  RefreshTokenCallback? onRefreshRequested;
  SessionExpiredCallback? onSessionExpired;

  /// Провайдер текущего языка для заголовка `Accept-Language`.
  String Function()? acceptLanguageProvider;

  /// Сохраняет access-токен только в памяти клиента.
  void setAccessToken(String? token) {
    _accessToken = token;
  }

  /// Возвращает текущий access-токен или `null`.
  String? get accessToken => _accessToken;

  void _configureInterceptors() {
    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (RequestOptions options, RequestInterceptorHandler handler) {
          final String? token = _accessToken;

          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $token';
          }

          final String? language = acceptLanguageProvider?.call();

          if (language != null && language.isNotEmpty) {
            options.headers['Accept-Language'] = language;
          }

          _removeEmptyQueryParameters(options);
          handler.next(options);
        },
        onError: (DioException error, ErrorInterceptorHandler handler) async {
          final RequestOptions options = error.requestOptions;
          final int? statusCode = error.response?.statusCode;
          final bool alreadyRetried = options.extra['retried'] == true;
          final bool isExcluded = _isRefreshExcluded(options.path);

          if (statusCode != 401 || isExcluded) {
            handler.next(error);
            return;
          }

          if (alreadyRetried) {
            onSessionExpired?.call();
            handler.next(error);
            return;
          }

          final String? newToken = await _performSingleFlightRefresh();

          if (newToken == null) {
            onSessionExpired?.call();
            handler.next(error);
            return;
          }

          options.extra['retried'] = true;
          options.headers['Authorization'] = 'Bearer $newToken';

          try {
            final Response<dynamic> response =
                await dio.fetch<dynamic>(options);
            handler.resolve(response);
          } on DioException catch (retryError) {
            handler.next(retryError);
          }
        },
      ),
    );
  }

  void _removeEmptyQueryParameters(RequestOptions options) {
    if (options.queryParameters.isEmpty) {
      return;
    }

    options.queryParameters = <String, dynamic>{
      for (final MapEntry<String, dynamic> entry
          in options.queryParameters.entries)
        if (entry.value != null &&
            (entry.value is! String || entry.value.isNotEmpty))
          entry.key: entry.value,
    };
  }

  bool _isRefreshExcluded(String path) {
    return path.contains('/api/v1/auth/login') ||
        path.contains('/api/v1/auth/register') ||
        path.contains('/api/v1/auth/refresh') ||
        path.contains('/api/v1/auth/logout') ||
        path.contains('/api/v1/meta');
  }

  Future<String?> _performSingleFlightRefresh() {
    final Future<String?>? current = _refreshFuture;

    if (current != null) {
      return current;
    }

    final Completer<String?> completer = Completer<String?>();
    _refreshFuture = completer.future;

    () async {
      try {
        final RefreshTokenCallback? callback = onRefreshRequested;
        final String? token = callback == null ? null : await callback();
        completer.complete(token);
      } catch (_) {
        completer.complete(null);
      } finally {
        _refreshFuture = null;
      }
    }();

    return completer.future;
  }
}
