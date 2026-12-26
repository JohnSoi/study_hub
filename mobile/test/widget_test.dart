/// Widget-тесты ключевых экранов мобильного приложения StudyHub.
library;

import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:studyhub_mobile/app/app.dart';
import 'package:studyhub_mobile/core/api/api_client.dart';
import 'package:studyhub_mobile/core/api/api_error.dart';
import 'package:studyhub_mobile/core/api/app_models.dart';
import 'package:studyhub_mobile/core/api/app_services.dart';
import 'package:studyhub_mobile/core/config/app_config.dart';
import 'package:studyhub_mobile/core/consts.dart';
import 'package:studyhub_mobile/core/session/auth_session.dart';
import 'package:studyhub_mobile/core/settings/app_settings.dart';
import 'package:studyhub_mobile/l10n/app_localizations.dart';

import 'support/fakes.dart';

class _WidgetHarness {
  _WidgetHarness({
    required this.session,
    required this.settings,
    required this.repository,
    required this.apiClient,
    required this.storage,
    required this.push,
  });

  final AuthSession session;
  final AppSettings settings;
  final FakeAuthRepository repository;
  final ApiClient apiClient;
  final InMemoryKeyValueStorage storage;
  final FakePushTokenProvider push;
}

Future<_WidgetHarness> _pumpApp(
  WidgetTester tester, {
  Map<String, String>? initialStorage,
  void Function(FakeAuthRepository repository)? configure,
  bool initialize = true,
  bool settle = true,
  String? fcmToken,
}) async {
  final InMemoryKeyValueStorage storage =
      InMemoryKeyValueStorage(initialStorage);
  final FakeAuthRepository repository = FakeAuthRepository();
  configure?.call(repository);
  final ApiClient apiClient = ApiClient(baseUrl: 'http://test.local');
  final AppServices services =
      AppServices.create(apiClient: apiClient, storage: storage);
  final FakePushTokenProvider push = FakePushTokenProvider(token: fcmToken);
  final AppSettings settings = AppSettings(storage: storage);
  await settings.load();
  final AuthSession session = AuthSession(
    repository: repository,
    apiClient: apiClient,
    storage: storage,
    pushTokenProvider: push,
    onLocalDataCleanup: services.cache.clearAll,
  );
  apiClient.acceptLanguageProvider = () => settings.localeCode;

  if (initialize) {
    await session.initialize();
  }

  await tester.pumpWidget(
    StudyHubApp(
      session: session,
      settings: settings,
      services: services,
    ),
  );

  if (settle) {
    await tester.pumpAndSettle();
  } else {
    await tester.pump();
  }

  return _WidgetHarness(
    session: session,
    settings: settings,
    repository: repository,
    apiClient: apiClient,
    storage: storage,
    push: push,
  );
}

Map<String, String> _storedSession() {
  return <String, String>{
    refreshTokenStorageKey: 'stored-refresh',
    deviceIdStorageKey: 'device-1',
  };
}

Future<void> _fillLogin(
    WidgetTester tester, String email, String password) async {
  await tester.enterText(find.byKey(const Key('login-email')), email);
  await tester.enterText(find.byKey(const Key('login-password')), password);
}

Future<void> _tapVisible(WidgetTester tester, Key key) async {
  final Finder finder = find.byKey(key);
  await tester.ensureVisible(finder);
  await tester.tap(finder);
  await tester.pumpAndSettle();
}

void main() {
  final AppLocalizations ru = lookupAppLocalizations(const Locale('ru'));
  final AppLocalizations en = lookupAppLocalizations(const Locale('en'));

  testWidgets('показывает экран загрузки во время инициализации',
      (WidgetTester tester) async {
    await _pumpApp(tester, initialize: false, settle: false);

    expect(find.text(ru.loading), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsWidgets);

    await tester.pumpWidget(const SizedBox.shrink());
  });

  testWidgets(
      'показывает экран обновления при min_app_version выше текущей версии',
      (WidgetTester tester) async {
    await _pumpApp(
      tester,
      configure: (FakeAuthRepository repository) {
        repository.meta = const MetaInfo(
          apiVersion: 'v1',
          minAndroidVersion: '9.9.9',
          minIosVersion: '9.9.9',
        );
      },
    );

    expect(find.text(ru.updateTitle), findsOneWidget);
    expect(find.text(ru.updateMessage('9.9.9', AppConfig.appVersion)),
        findsOneWidget);
    expect(find.byKey(const Key('login-email')), findsNothing);
  });

  testWidgets(
      'вход переводит на домашний экран и передаёт device_id и FCM-токен',
      (WidgetTester tester) async {
    final _WidgetHarness harness =
        await _pumpApp(tester, fcmToken: 'fcm-token');

    expect(find.text(ru.loginTitle), findsOneWidget);
    await _fillLogin(tester, 'student@example.com', 'very-long-password-123');
    await _tapVisible(tester, const Key('login-submit'));

    expect(find.text(ru.homeTitle), findsOneWidget);
    expect(find.text(ru.welcome('Test Student')), findsOneWidget);
    expect(harness.session.status, AuthStatus.authenticated);
    expect(harness.repository.loginCalls, 1);
    expect(harness.repository.lastLoginDeviceId, harness.session.deviceId);
    expect(harness.repository.lastLoginFcmToken, 'fcm-token');
    expect(harness.storage.values[refreshTokenStorageKey], 'refresh-token');
  });

  testWidgets('валидирует email и пароль до отправки запроса',
      (WidgetTester tester) async {
    final _WidgetHarness harness = await _pumpApp(tester);

    await _fillLogin(tester, 'not-an-email', 'short');
    await _tapVisible(tester, const Key('login-submit'));

    expect(find.text(ru.validationEmailInvalid), findsOneWidget);
    expect(find.text(ru.validationPasswordShort), findsOneWidget);
    expect(harness.repository.loginCalls, 0);
  });

  testWidgets('показывает локализованную ошибку неверных данных входа',
      (WidgetTester tester) async {
    final _WidgetHarness harness = await _pumpApp(
      tester,
      configure: (FakeAuthRepository repository) {
        repository.loginError =
            const ApiException(code: 'invalid_credentials', statusCode: 401);
      },
    );

    await _fillLogin(tester, 'student@example.com', 'very-long-password-123');
    await _tapVisible(tester, const Key('login-submit'));

    expect(find.byKey(const Key('login-error')), findsOneWidget);
    expect(find.text(ru.errorInvalidCredentials), findsOneWidget);
    expect(harness.session.status, AuthStatus.unauthenticated);
  });

  testWidgets(
      'после невосстановимой сессии показывает баннер и пускает войти снова',
      (WidgetTester tester) async {
    final _WidgetHarness harness = await _pumpApp(
      tester,
      initialStorage: _storedSession(),
      configure: (FakeAuthRepository repository) {
        repository.refreshError =
            const ApiException(code: 'invalid_token', statusCode: 401);
      },
    );

    expect(harness.session.sessionExpired, isTrue);
    expect(find.byKey(const Key('session-expired-banner')), findsOneWidget);
    expect(find.text(ru.sessionExpired), findsOneWidget);

    harness.repository.refreshError = null;
    await _fillLogin(tester, 'student@example.com', 'very-long-password-123');
    await _tapVisible(tester, const Key('login-submit'));

    expect(find.text(ru.homeTitle), findsOneWidget);
    expect(harness.session.sessionExpired, isFalse);
    expect(harness.storage.values[refreshTokenStorageKey], 'refresh-token');
  });

  testWidgets(
      'регистрация показывает ошибку email_taken и затем выполняет вход',
      (WidgetTester tester) async {
    final _WidgetHarness harness = await _pumpApp(
      tester,
      configure: (FakeAuthRepository repository) {
        repository.registerError =
            const ApiException(code: 'email_taken', statusCode: 409);
      },
    );

    await tester.tap(find.byKey(const Key('login-register-link')));
    await tester.pumpAndSettle();
    expect(find.text(ru.registerTitle), findsOneWidget);

    await tester.enterText(
        find.byKey(const Key('register-full-name')), 'New Student');
    await tester.enterText(
        find.byKey(const Key('register-email')), 'new@example.com');
    await tester.enterText(
        find.byKey(const Key('register-password')), 'very-long-password-123');
    await _tapVisible(tester, const Key('register-submit'));

    expect(find.byKey(const Key('register-error')), findsOneWidget);
    expect(find.text(ru.errorEmailTaken), findsOneWidget);
    expect(harness.repository.registerCalls, 1);
    expect(harness.session.status, AuthStatus.unauthenticated);

    harness.repository.registerError = null;
    await _tapVisible(tester, const Key('register-submit'));

    expect(find.text(ru.homeTitle), findsOneWidget);
    expect(find.text(ru.welcome('New Student')), findsOneWidget);
    expect(harness.repository.registerCalls, 2);
    expect(harness.repository.loginCalls, 1);
    expect(harness.session.status, AuthStatus.authenticated);
  });

  testWidgets('выход с подтверждением возвращает на экран входа',
      (WidgetTester tester) async {
    final _WidgetHarness harness = await _pumpApp(
      tester,
      initialStorage: _storedSession(),
    );

    expect(find.text(ru.homeTitle), findsOneWidget);
    await _tapVisible(tester, const Key('home-logout'));
    expect(find.text(ru.logoutConfirmTitle), findsOneWidget);
    await _tapVisible(tester, const Key('logout-confirm'));

    expect(find.text(ru.loginTitle), findsOneWidget);
    expect(harness.repository.logoutCalls, 1);
    expect(harness.storage.values.containsKey(refreshTokenStorageKey), isFalse);
    expect(harness.session.status, AuthStatus.unauthenticated);
  });

  testWidgets('настройки переключают язык интерфейса и тему с сохранением',
      (WidgetTester tester) async {
    final _WidgetHarness harness = await _pumpApp(tester);

    expect(find.text(ru.loginTitle), findsOneWidget);
    await tester.tap(find.byKey(const Key('settings-button')));
    await tester.pumpAndSettle();
    expect(find.text(ru.settingsTitle), findsOneWidget);

    await tester.tap(find.text(ru.languageEnglish));
    await tester.pumpAndSettle();
    expect(find.text(en.loginTitle), findsOneWidget);
    expect(harness.settings.localeCode, 'en');
    expect(harness.storage.values[localeStorageKey], 'en');

    await tester.tap(find.text(en.themeDark));
    await tester.pumpAndSettle();
    expect(harness.settings.themeMode, ThemeMode.dark);
    expect(harness.storage.values[themeModeStorageKey], 'dark');
  });
}
