/// Контроллер сессии StudyHub: вход, регистрация, восстановление и выход.
library;

import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../api/api_error.dart';
import '../api/app_models.dart';
import '../api/auth_repository.dart';
import '../config/app_config.dart';
import '../consts.dart';
import '../device/device_id.dart';
import '../push/push_token_provider.dart';
import '../storage/key_value_storage.dart';
import '../version/version_utils.dart';

/// Состояние жизненного цикла сессии пользователя.
enum AuthStatus {
  /// Приложение проверяет версию и восстанавливает сессию.
  initializing,

  /// Текущая версия приложения ниже минимально допустимой.
  updateRequired,

  /// Пользователь не аутентифицирован.
  unauthenticated,

  /// Пользователь вошёл, профиль загружен.
  authenticated,
}

/// Управляет токенами, профилем пользователя, устройством и статусом сессии.
class AuthSession extends ChangeNotifier {
  /// Создаёт контроллер сессии и подключает обработчики обновления токена.
  AuthSession({
    required AuthRepository repository,
    required ApiClient apiClient,
    required KeyValueStorage storage,
    required PushTokenProvider pushTokenProvider,
    Future<void> Function()? onLocalDataCleanup,
  })  : _repository = repository,
        _apiClient = apiClient,
        _storage = storage,
        _pushTokenProvider = pushTokenProvider,
        _onLocalDataCleanup = onLocalDataCleanup {
    _apiClient.onRefreshRequested = _refreshAccessToken;
    _apiClient.onSessionExpired = handleSessionExpired;
  }

  final AuthRepository _repository;
  final ApiClient _apiClient;
  final KeyValueStorage _storage;
  final PushTokenProvider _pushTokenProvider;
  final Future<void> Function()? _onLocalDataCleanup;

  AuthStatus _status = AuthStatus.initializing;
  AppUser? _user;
  String? _deviceId;
  String? _minRequiredVersion;
  String? _refreshToken;
  bool _sessionExpired = false;
  StreamSubscription<String>? _tokenRefreshSubscription;

  /// Текущий статус сессии.
  AuthStatus get status => _status;

  /// Профиль аутентифицированного пользователя или `null`.
  AppUser? get user => _user;

  /// Идентификатор устройства, сохранённый в безопасном хранилище.
  String? get deviceId => _deviceId;

  /// Минимальная требуемая версия приложения при статусе [AuthStatus.updateRequired].
  String? get minRequiredVersion => _minRequiredVersion;

  /// Признак того, что сессия была завершена из-за недействительного refresh-токена.
  bool get sessionExpired => _sessionExpired;

  /// Платформа устройства для API (`android`, `ios`, `web`).
  String get platform => AppConfig.platformName;

  /// Версия приложения для заголовка `X-App-Version`.
  String get appVersion => AppConfig.appVersion;

  /// Инициализирует устройство, проверяет минимальную версию и восстанавливает сессию.
  Future<void> initialize() async {
    _setStatus(AuthStatus.initializing);

    try {
      await _ensureDeviceId();
      _subscribeTokenRefresh();
      final bool requiresUpdate = await _checkMinimumVersion();

      if (requiresUpdate) {
        _setStatus(AuthStatus.updateRequired);
        return;
      }

      await _restoreSession();
    } catch (_) {
      _apiClient.setAccessToken(null);
      _refreshToken = null;
      _user = null;
      _setStatus(AuthStatus.unauthenticated);
    }
  }

  /// Выполняет вход и загружает профиль пользователя.
  ///
  /// [ApiException] с кодом ошибки backend пробрасывается вызывающему экрану
  /// для локализации сообщения.
  Future<void> login({
    required String email,
    required String password,
  }) async {
    final String deviceId = await _readOrCreateDeviceId();
    final String? fcmToken = await _pushTokenProvider.getToken();
    final TokenPair pair = await _repository.login(
      email: email.trim(),
      password: password,
      deviceId: deviceId,
      platform: AppConfig.platformName,
      appVersion: AppConfig.appVersion,
      fcmToken: fcmToken,
    );

    try {
      await _applyTokens(pair);
      final AppUser user = await _repository.fetchCurrentUser();
      _user = user;
      _sessionExpired = false;
      await _saveUserProfile(user);
      _setStatus(AuthStatus.authenticated);
    } catch (_) {
      await _clearLocalData(clearCache: false);
      _apiClient.setAccessToken(null);
      rethrow;
    }
  }

  /// Регистрирует студента и автоматически выполняет вход.
  Future<void> register({
    required String email,
    required String password,
    required String fullName,
  }) async {
    await _repository.register(
      email: email.trim(),
      password: password,
      fullName: fullName.trim(),
    );
    await login(email: email, password: password);
  }

  /// Отзывает refresh-сессию на backend и очищает локальные токены.
  Future<void> logout() async {
    final String? refreshToken = _refreshToken ?? await _readRefreshToken();
    final String? deviceId = _deviceId;

    try {
      if (refreshToken != null && refreshToken.isNotEmpty && deviceId != null) {
        await _repository.logout(
            refreshToken: refreshToken, deviceId: deviceId);
      }
    } catch (_) {
      // Локальный выход выполняется даже при сетевой ошибке.
    }

    await _clearLocalData();
    _apiClient.setAccessToken(null);
    _user = null;
    _sessionExpired = false;
    _setStatus(AuthStatus.unauthenticated);
  }

  /// Обрабатывает невосстановимый `401`: очищает сессию и переводит на вход.
  void handleSessionExpired() {
    if (_status == AuthStatus.unauthenticated) {
      return;
    }

    _apiClient.setAccessToken(null);
    _user = null;
    _refreshToken = null;
    _sessionExpired = true;
    unawaited(_clearLocalData());
    _setStatus(AuthStatus.unauthenticated);
  }

  @override
  void dispose() {
    _tokenRefreshSubscription?.cancel();
    _apiClient.onRefreshRequested = null;
    _apiClient.onSessionExpired = null;
    super.dispose();
  }

  Future<bool> _checkMinimumVersion() async {
    try {
      final MetaInfo meta = await _repository.fetchMeta();
      final String minimum = AppConfig.platformName == 'ios'
          ? meta.minIosVersion
          : meta.minAndroidVersion;

      if (VersionUtils.isLower(AppConfig.appVersion, minimum)) {
        _minRequiredVersion = minimum;
        return true;
      }

      _minRequiredVersion = null;
      return false;
    } catch (_) {
      return false;
    }
  }

  Future<void> _ensureDeviceId() async {
    if (_deviceId != null && _deviceId!.isNotEmpty) {
      return;
    }

    String? stored = await _storage.read(deviceIdStorageKey);

    if (stored == null || stored.isEmpty) {
      stored = generateDeviceId();
      await _storage.write(deviceIdStorageKey, stored);
    }

    _deviceId = stored;
  }

  Future<String> _readOrCreateDeviceId() async {
    await _ensureDeviceId();
    return _deviceId!;
  }

  Future<String?> _readRefreshToken() async {
    final String? stored = await _storage.read(refreshTokenStorageKey);

    if (stored == null || stored.isEmpty) {
      return null;
    }

    _refreshToken = stored;
    return stored;
  }

  Future<void> _restoreSession() async {
    final String? refreshToken = await _readRefreshToken();

    if (refreshToken == null) {
      _setStatus(AuthStatus.unauthenticated);
      return;
    }

    try {
      final TokenPair pair = await _repository.refresh(
        refreshToken: refreshToken,
        deviceId: _deviceId!,
      );
      await _applyTokens(pair);
      final AppUser user = await _repository.fetchCurrentUser();
      _user = user;
      _sessionExpired = false;
      await _saveUserProfile(user);
      _setStatus(AuthStatus.authenticated);
      await _registerDeviceBestEffort();
    } on ApiException catch (error) {
      _apiClient.setAccessToken(null);

      if (error.isTransportError) {
        _refreshToken = null;
        final AppUser? cachedUser = await _readCachedUserProfile();

        if (cachedUser != null) {
          _user = cachedUser;
          _sessionExpired = false;
          _setStatus(AuthStatus.authenticated);
          return;
        }
      } else {
        await _clearLocalData();
        _refreshToken = null;
        _sessionExpired = true;
      }

      _setStatus(AuthStatus.unauthenticated);
    }
  }

  Future<String?> _refreshAccessToken() async {
    final String? refreshToken = _refreshToken ?? await _readRefreshToken();
    final String? deviceId = _deviceId;

    if (refreshToken == null || deviceId == null) {
      return null;
    }

    try {
      final TokenPair pair = await _repository.refresh(
        refreshToken: refreshToken,
        deviceId: deviceId,
      );
      await _applyTokens(pair);
      return pair.accessToken;
    } catch (_) {
      return null;
    }
  }

  Future<void> _applyTokens(TokenPair pair) async {
    _apiClient.setAccessToken(pair.accessToken);
    _refreshToken = pair.refreshToken;
    await _storage.write(refreshTokenStorageKey, pair.refreshToken);
  }

  Future<void> _clearLocalData({bool clearCache = true}) async {
    _refreshToken = null;

    try {
      await _storage.delete(refreshTokenStorageKey);
      await _storage.delete(userProfileStorageKey);
    } catch (_) {
      // Очистка локального хранилища не должна прерывать выход.
    }

    if (clearCache) {
      try {
        await _onLocalDataCleanup?.call();
      } catch (_) {
        // Ошибка очистки кэша не должна прерывать выход.
      }
    }
  }

  Future<void> _saveUserProfile(AppUser user) async {
    try {
      await _storage.write(userProfileStorageKey, jsonEncode(user.toJson()));
    } catch (_) {
      // Профиль для офлайн-восстановления не критичен для входа.
    }
  }

  Future<AppUser?> _readCachedUserProfile() async {
    try {
      final String? raw = await _storage.read(userProfileStorageKey);

      if (raw == null || raw.isEmpty) {
        return null;
      }

      final dynamic decoded = jsonDecode(raw);

      if (decoded is Map<String, dynamic>) {
        return AppUser.fromJson(decoded);
      }
    } catch (_) {
      // Повреждённый кэш профиля игнорируется.
    }

    return null;
  }

  Future<void> _registerDeviceBestEffort() async {
    final String? deviceId = _deviceId;

    if (deviceId == null) {
      return;
    }

    try {
      final String? fcmToken = await _pushTokenProvider.getToken();
      await _repository.registerDevice(
        deviceId: deviceId,
        platform: AppConfig.platformName,
        appVersion: AppConfig.appVersion,
        fcmToken: fcmToken,
      );
    } catch (_) {
      // Регистрация устройства не должна блокировать вход.
    }
  }

  void _subscribeTokenRefresh() {
    _tokenRefreshSubscription ??=
        _pushTokenProvider.onTokenRefresh.listen((String token) async {
      if (_status != AuthStatus.authenticated) {
        return;
      }

      final String? deviceId = _deviceId;

      if (deviceId == null) {
        return;
      }

      try {
        await _repository.registerDevice(
          deviceId: deviceId,
          platform: AppConfig.platformName,
          appVersion: AppConfig.appVersion,
          fcmToken: token,
        );
      } catch (_) {
        // Ошибка обновления FCM-токена не должна ломать сессию.
      }
    });
  }

  void _setStatus(AuthStatus status) {
    _status = status;
    notifyListeners();
  }
}
