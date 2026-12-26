/// Модульные тесты контроллера сессии [AuthSession].
library;

import 'package:flutter_test/flutter_test.dart';
import 'package:studyhub_mobile/core/api/api_client.dart';
import 'package:studyhub_mobile/core/api/api_error.dart';
import 'package:studyhub_mobile/core/api/app_models.dart';
import 'package:studyhub_mobile/core/consts.dart';
import 'package:studyhub_mobile/core/session/auth_session.dart';
import 'package:studyhub_mobile/core/settings/app_settings.dart';

import 'support/fakes.dart';

class _Harness {
  _Harness({
    required this.session,
    required this.apiClient,
    required this.repository,
    required this.storage,
    required this.push,
    required this.settings,
  });

  final AuthSession session;
  final ApiClient apiClient;
  final FakeAuthRepository repository;
  final InMemoryKeyValueStorage storage;
  final FakePushTokenProvider push;
  final AppSettings settings;
}

_Harness _createHarness({
  Map<String, String>? initialStorage,
  String? fcmToken,
}) {
  final InMemoryKeyValueStorage storage =
      InMemoryKeyValueStorage(initialStorage);
  final FakeAuthRepository repository = FakeAuthRepository();
  final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
  final FakePushTokenProvider push = FakePushTokenProvider(token: fcmToken);
  final AuthSession session = AuthSession(
    repository: repository,
    apiClient: apiClient,
    storage: storage,
    pushTokenProvider: push,
  );

  return _Harness(
    session: session,
    apiClient: apiClient,
    repository: repository,
    storage: storage,
    push: push,
    settings: AppSettings(storage: storage),
  );
}

Map<String, String> _storedSession() {
  return <String, String>{
    refreshTokenStorageKey: 'stored-refresh',
    deviceIdStorageKey: 'device-1',
  };
}

void main() {
  group('AuthSession.initialize', () {
    test(
        'без сохранённого токена создаёт device_id и переходит в unauthenticated',
        () async {
      final _Harness harness = _createHarness();
      await harness.session.initialize();

      expect(harness.session.status, AuthStatus.unauthenticated);
      expect(harness.session.sessionExpired, isFalse);
      expect(harness.repository.metaCalls, 1);
      expect(harness.repository.refreshCalls, 0);
      expect(harness.repository.registerDeviceCalls, 0);
      expect(harness.session.deviceId, isNotNull);
      expect(
          harness.storage.values[deviceIdStorageKey], harness.session.deviceId);
      expect(harness.session.user, isNull);
    });

    test('восстанавливает сессию по refresh-токену и регистрирует устройство',
        () async {
      final _Harness harness = _createHarness(
        initialStorage: _storedSession(),
        fcmToken: 'fcm-1',
      );
      await harness.session.initialize();

      expect(harness.session.status, AuthStatus.authenticated);
      expect(harness.session.user?.fullName, 'Test Student');
      expect(harness.session.deviceId, 'device-1');
      expect(harness.repository.refreshCalls, 1);
      expect(harness.repository.lastRefreshToken, 'stored-refresh');
      expect(harness.repository.lastRefreshDeviceId, 'device-1');
      expect(harness.apiClient.accessToken, 'restored-access-token');
      expect(harness.storage.values[refreshTokenStorageKey],
          'rotated-refresh-token');
      expect(harness.repository.registerDeviceCalls, 1);
      expect(
          harness.repository.deviceRegistrations.single['fcm_token'], 'fcm-1');
      expect(harness.repository.deviceRegistrations.single['device_id'],
          'device-1');
      expect(harness.repository.deviceRegistrations.single['platform'],
          harness.session.platform);
      expect(harness.repository.deviceRegistrations.single['app_version'],
          harness.session.appVersion);
    });

    test('переходит в updateRequired при устаревшей версии приложения',
        () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      harness.repository.meta = const MetaInfo(
        apiVersion: 'v1',
        minAndroidVersion: '9.9.9',
        minIosVersion: '9.9.9',
      );
      await harness.session.initialize();

      expect(harness.session.status, AuthStatus.updateRequired);
      expect(harness.session.minRequiredVersion, '9.9.9');
      expect(harness.repository.refreshCalls, 0);
      expect(harness.apiClient.accessToken, isNull);
    });

    test(
        'при недействительном refresh-токене очищает сессию и выставляет sessionExpired',
        () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      harness.repository.refreshError =
          const ApiException(code: 'invalid_token', statusCode: 401);
      await harness.session.initialize();

      expect(harness.session.status, AuthStatus.unauthenticated);
      expect(harness.session.sessionExpired, isTrue);
      expect(
          harness.storage.values.containsKey(refreshTokenStorageKey), isFalse);
      expect(harness.apiClient.accessToken, isNull);
    });

    test('при сетевой ошибке восстановления сохраняет refresh-токен', () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      harness.repository.refreshError =
          const ApiException(code: 'network_error');
      await harness.session.initialize();

      expect(harness.session.status, AuthStatus.unauthenticated);
      expect(harness.session.sessionExpired, isFalse);
      expect(harness.storage.values[refreshTokenStorageKey], 'stored-refresh');
      expect(harness.apiClient.accessToken, isNull);
    });
  });

  group('AuthSession.login и register', () {
    test('вход сохраняет токены, передаёт device_id/FCM и загружает профиль',
        () async {
      final _Harness harness = _createHarness(fcmToken: 'fcm-login');
      await harness.session.initialize();
      harness.repository.loginTokens = const TokenPair(
        accessToken: 'login-access',
        refreshToken: 'login-refresh',
      );

      await harness.session.login(
        email: ' student@example.com ',
        password: 'very-long-password-123',
      );

      expect(harness.session.status, AuthStatus.authenticated);
      expect(harness.session.user?.email, 'student@example.com');
      expect(harness.repository.loginCalls, 1);
      expect(harness.repository.lastLoginEmail, 'student@example.com');
      expect(harness.repository.lastLoginPassword, 'very-long-password-123');
      expect(harness.repository.lastLoginDeviceId, harness.session.deviceId);
      expect(harness.repository.lastLoginPlatform, harness.session.platform);
      expect(
          harness.repository.lastLoginAppVersion, harness.session.appVersion);
      expect(harness.repository.lastLoginFcmToken, 'fcm-login');
      expect(harness.apiClient.accessToken, 'login-access');
      expect(harness.storage.values[refreshTokenStorageKey], 'login-refresh');
    });

    test('ошибка входа пробрасывается и не оставляет токенов', () async {
      final _Harness harness = _createHarness();
      await harness.session.initialize();
      harness.repository.loginError =
          const ApiException(code: 'invalid_credentials', statusCode: 401);

      await expectLater(
        harness.session.login(
            email: 'student@example.com', password: 'very-long-password-123'),
        throwsA(isA<ApiException>()),
      );

      expect(harness.session.status, AuthStatus.unauthenticated);
      expect(harness.session.user, isNull);
      expect(harness.apiClient.accessToken, isNull);
      expect(
          harness.storage.values.containsKey(refreshTokenStorageKey), isFalse);
    });

    test('регистрация создаёт студента и автоматически выполняет вход',
        () async {
      final _Harness harness = _createHarness();
      await harness.session.initialize();

      await harness.session.register(
        email: 'new@example.com',
        password: 'very-long-password-123',
        fullName: ' New Student ',
      );

      expect(harness.repository.registerCalls, 1);
      expect(harness.repository.loginCalls, 1);
      expect(harness.repository.lastLoginEmail, 'new@example.com');
      expect(harness.session.status, AuthStatus.authenticated);
      expect(harness.session.user?.fullName, 'New Student');
      expect(harness.storage.values[refreshTokenStorageKey], 'refresh-token');
    });
  });

  group('AuthSession сессия и устройства', () {
    test('logout отзывает refresh-сессию и очищает локальные данные', () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      await harness.session.initialize();

      await harness.session.logout();

      expect(harness.repository.logoutCalls, 1);
      expect(
          harness.repository.lastLogoutRefreshToken, 'rotated-refresh-token');
      expect(
          harness.storage.values.containsKey(refreshTokenStorageKey), isFalse);
      expect(harness.apiClient.accessToken, isNull);
      expect(harness.session.status, AuthStatus.unauthenticated);
      expect(harness.session.sessionExpired, isFalse);
      expect(harness.session.user, isNull);
    });

    test('callback обновления токена ротирует пару и обновляет access в памяти',
        () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      await harness.session.initialize();
      harness.repository.refreshTokens = const TokenPair(
        accessToken: 'next-access',
        refreshToken: 'next-refresh',
      );

      final String? token = await harness.apiClient.onRefreshRequested!();

      expect(token, 'next-access');
      expect(harness.repository.refreshCalls, 2);
      expect(harness.repository.lastRefreshToken, 'rotated-refresh-token');
      expect(harness.apiClient.accessToken, 'next-access');
      expect(harness.storage.values[refreshTokenStorageKey], 'next-refresh');
    });

    test('handleSessionExpired очищает сессию и переводит на вход', () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      await harness.session.initialize();

      harness.session.handleSessionExpired();
      await Future<void>.delayed(Duration.zero);

      expect(harness.session.status, AuthStatus.unauthenticated);
      expect(harness.session.sessionExpired, isTrue);
      expect(harness.session.user, isNull);
      expect(harness.apiClient.accessToken, isNull);
      expect(
          harness.storage.values.containsKey(refreshTokenStorageKey), isFalse);
    });

    test('новая FCM-токен регистрация обновляет устройство при активной сессии',
        () async {
      final _Harness harness = _createHarness(initialStorage: _storedSession());
      harness.push.token = 'fcm-initial';
      await harness.session.initialize();
      expect(harness.repository.registerDeviceCalls, 1);

      harness.push.tokenController.add('fcm-refreshed');
      await Future<void>.delayed(Duration.zero);
      await Future<void>.delayed(Duration.zero);

      expect(harness.repository.registerDeviceCalls, 2);
      expect(harness.repository.deviceRegistrations.last['fcm_token'],
          'fcm-refreshed');
    });
  });
}
