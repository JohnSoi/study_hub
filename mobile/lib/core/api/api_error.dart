/// Разбор ошибок HTTP API StudyHub для мобильного клиента.
library;

import 'package:dio/dio.dart';

/// Выполняет вызов API, преобразуя [DioException] в безопасную [ApiException].
Future<T> runApiCall<T>(Future<T> Function() action) async {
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

/// Доменная ошибка API с безопасным кодом и HTTP-статусом.
class ApiException implements Exception {
  /// Создаёт ошибку API.
  const ApiException({required this.code, this.statusCode});

  /// Преобразует [DioException] в безопасную [ApiException].
  factory ApiException.fromDio(DioException error) {
    final Response<dynamic>? response = error.response;

    if (response == null) {
      switch (error.type) {
        case DioExceptionType.connectionTimeout:
        case DioExceptionType.sendTimeout:
        case DioExceptionType.receiveTimeout:
          return const ApiException(code: 'timeout');
        case DioExceptionType.connectionError:
          return const ApiException(code: 'network_error');
        default:
          if (error.error is ApiException) {
            return error.error! as ApiException;
          }

          return const ApiException(code: 'unknown_error');
      }
    }

    final int? status = response.statusCode;
    String code = 'http_error';
    final dynamic data = response.data;

    if (data is Map<String, dynamic>) {
      final dynamic errorPayload = data['error'];

      if (errorPayload is Map<String, dynamic>) {
        final dynamic rawCode = errorPayload['code'];

        if (rawCode is String && rawCode.isNotEmpty) {
          code = rawCode;
        }
      }
    }

    return ApiException(code: code, statusCode: status);
  }

  /// Код ошибки backend или локальный код (`network_error`, `timeout`).
  final String code;

  /// HTTP-статус ответа, если он получен.
  final int? statusCode;

  /// Признак сетевой ошибки или таймаута без ответа сервера.
  bool get isTransportError => code == 'network_error' || code == 'timeout';

  @override
  String toString() => 'ApiException($code, status=$statusCode)';
}
