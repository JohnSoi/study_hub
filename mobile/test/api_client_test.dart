/// Модульные тесты локализации ошибок API и single-flight обновления токена.
library;

import 'dart:async';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart' show Locale;
import 'package:studyhub_mobile/core/api/api_client.dart';
import 'package:studyhub_mobile/core/api/api_error.dart';
import 'package:studyhub_mobile/core/api/api_error_messages.dart';
import 'package:studyhub_mobile/l10n/app_localizations.dart';

class _FakeHttpClientAdapter implements HttpClientAdapter {
  int protectedCalls = 0;
  int refreshCalls = 0;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    if (options.path.contains('/api/v1/protected')) {
      protectedCalls += 1;

      if (options.headers['Authorization'] == 'Bearer new-access') {
        return ResponseBody.fromString(
          '{"ok":true}',
          200,
          headers: <String, List<String>>{
            Headers.contentTypeHeader: <String>['application/json'],
          },
        );
      }

      return ResponseBody.fromString(
        '{"error":{"code":"invalid_token","message":"expired"}}',
        401,
        headers: <String, List<String>>{
          Headers.contentTypeHeader: <String>['application/json'],
        },
      );
    }

    if (options.path.contains('/api/v1/auth/login')) {
      refreshCalls += 1;

      return ResponseBody.fromString(
        '{"error":{"code":"invalid_credentials","message":"bad"}}',
        401,
        headers: <String, List<String>>{
          Headers.contentTypeHeader: <String>['application/json'],
        },
      );
    }

    return ResponseBody.fromString(
      '{"error":{"code":"invalid_token"}}',
      401,
      headers: <String, List<String>>{
        Headers.contentTypeHeader: <String>['application/json'],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}

class _QueryCapturingAdapter implements HttpClientAdapter {
  Map<String, dynamic>? lastQuery;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<List<int>>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    lastQuery = Map<String, dynamic>.of(options.queryParameters);

    return ResponseBody.fromString(
      '{}',
      200,
      headers: <String, List<String>>{
        Headers.contentTypeHeader: <String>['application/json'],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}

void main() {
  group('localizeApiError', () {
    late AppLocalizations en;
    late AppLocalizations ru;

    setUp(() async {
      en = await AppLocalizations.delegate.load(const Locale('en'));
      ru = await AppLocalizations.delegate.load(const Locale('ru'));
    });

    test('переводит доменные коды ошибок', () {
      expect(
          localizeApiError(en, const ApiException(code: 'invalid_credentials')),
          en.errorInvalidCredentials);
      expect(localizeApiError(ru, const ApiException(code: 'email_taken')),
          ru.errorEmailTaken);
      expect(localizeApiError(ru, const ApiException(code: 'invalid_password')),
          ru.errorInvalidPassword);
      expect(localizeApiError(en, const ApiException(code: 'device_in_use')),
          en.errorDeviceInUse);
      expect(localizeApiError(en, const ApiException(code: 'network_error')),
          en.errorNetwork);
      expect(localizeApiError(ru, const ApiException(code: 'timeout')),
          ru.errorTimeout);
    });

    test('использует HTTP-статус и безопасный fallback', () {
      expect(
          localizeApiError(
              en, const ApiException(code: 'http_error', statusCode: 403)),
          en.errorForbidden);
      expect(
          localizeApiError(
              en, const ApiException(code: 'http_error', statusCode: 500)),
          en.errorInternal);
      expect(localizeApiError(en, const ApiException(code: 'unknown_code')),
          en.errorUnknown);
      expect(localizeApiError(en, StateError('boom')), en.errorUnknown);
    });
  });

  group('ApiClient refresh', () {
    test('выполняет single-flight refresh для параллельных 401', () async {
      final ApiClient client = ApiClient(baseUrl: 'http://test.local');
      final _FakeHttpClientAdapter adapter = _FakeHttpClientAdapter();
      client.dio.httpClientAdapter = adapter;
      client.setAccessToken('expired');

      int refreshCalls = 0;
      int expiredCalls = 0;
      client.onRefreshRequested = () async {
        refreshCalls += 1;
        await Future<void>.delayed(const Duration(milliseconds: 20));
        client.setAccessToken('new-access');
        return 'new-access';
      };
      client.onSessionExpired = () {
        expiredCalls += 1;
      };

      final List<Response<dynamic>> responses =
          await Future.wait(<Future<Response<dynamic>>>[
        client.dio.get<dynamic>('/api/v1/protected'),
        client.dio.get<dynamic>('/api/v1/protected'),
        client.dio.get<dynamic>('/api/v1/protected'),
      ]);

      expect(
          responses.every(
              (Response<dynamic> response) => response.statusCode == 200),
          isTrue);
      expect(adapter.protectedCalls, 6);
      expect(refreshCalls, 1);
      expect(expiredCalls, 0);
      expect(client.accessToken, 'new-access');
    });

    test('сообщает об истечении сессии, если refresh не удался', () async {
      final ApiClient client = ApiClient(baseUrl: 'http://test.local');
      final _FakeHttpClientAdapter adapter = _FakeHttpClientAdapter();
      client.dio.httpClientAdapter = adapter;
      client.setAccessToken('expired');

      int refreshCalls = 0;
      int expiredCalls = 0;
      client.onRefreshRequested = () async {
        refreshCalls += 1;
        await Future<void>.delayed(const Duration(milliseconds: 20));
        return null;
      };
      client.onSessionExpired = () {
        expiredCalls += 1;
      };

      final List<Object?> errors = await Future.wait<Object?>(<Future<Object?>>[
        client.dio.get<dynamic>('/api/v1/protected').then<Object?>(
            (Response<dynamic> r) => r,
            onError: (Object e) => e),
        client.dio.get<dynamic>('/api/v1/protected').then<Object?>(
            (Response<dynamic> r) => r,
            onError: (Object e) => e),
      ]);

      expect(errors.every((Object? error) => error is DioException), isTrue);
      expect(
        errors.every((Object? error) =>
            (error! as DioException).response?.statusCode == 401),
        isTrue,
      );
      expect(adapter.protectedCalls, 2);
      expect(refreshCalls, 1);
      expect(expiredCalls, 2);
    });

    test(
        'удаляет пустые необязательные query-параметры сгенерированного клиента',
        () async {
      final ApiClient client = ApiClient(baseUrl: 'http://test.local');
      final _QueryCapturingAdapter adapter = _QueryCapturingAdapter();
      client.dio.httpClientAdapter = adapter;

      await client.dio.get<dynamic>(
        '/api/v1/test',
        queryParameters: <String, dynamic>{
          'student_id': 'student-1',
          'branch_id': '',
          'status': '',
          'missing': null,
        },
      );

      expect(adapter.lastQuery, <String, dynamic>{'student_id': 'student-1'});
    });

    test('не перехватывает 401 на эндпоинтах входа и регистрации', () async {
      final ApiClient client = ApiClient(baseUrl: 'http://test.local');
      final _FakeHttpClientAdapter adapter = _FakeHttpClientAdapter();
      client.dio.httpClientAdapter = adapter;

      int refreshCalls = 0;
      client.onRefreshRequested = () async {
        refreshCalls += 1;
        return 'unexpected';
      };

      await expectLater(
        client.dio.post<dynamic>('/api/v1/auth/login'),
        throwsA(isA<DioException>()),
      );
      expect(refreshCalls, 0);
      expect(adapter.refreshCalls, 1);
    });
  });
}
