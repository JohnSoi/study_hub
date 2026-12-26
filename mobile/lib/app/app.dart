/// Корневой виджет мобильного приложения StudyHub.
library;

import 'dart:async';

import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../core/api/app_services.dart';
import '../core/push/push_notification_service.dart';
import '../core/push/push_route_resolver.dart';
import '../core/session/auth_session.dart';
import '../core/settings/app_settings.dart';
import '../core/theme/app_theme.dart';
import '../l10n/app_localizations.dart';
import 'app_scope.dart';
import 'router/app_router.dart';

/// Корневой `MaterialApp.router` с темами, локализациями, сервисами и push-переходами.
class StudyHubApp extends StatefulWidget {
  /// Создаёт корневой виджет приложения.
  const StudyHubApp({
    super.key,
    required this.session,
    required this.settings,
    required this.services,
    this.pushService = const NoopPushNotificationService(),
  });

  /// Контроллер сессии пользователя.
  final AuthSession session;

  /// Настройки темы и языка.
  final AppSettings settings;

  /// Репозитории данных приложения.
  final AppServices services;

  /// Источник push-переходов.
  final PushNotificationService pushService;

  @override
  State<StudyHubApp> createState() => _StudyHubAppState();
}

class _StudyHubAppState extends State<StudyHubApp> {
  late final GoRouter _router;
  StreamSubscription<PushNotificationPayload>? _pushSubscription;
  PushNotificationPayload? _pendingPush;

  @override
  void initState() {
    super.initState();
    _router = createAppRouter(
      session: widget.session,
      settings: widget.settings,
    );
    widget.session.addListener(_onSessionChanged);
    _pushSubscription =
        widget.pushService.onNotification.listen(_onPushNotification);
    _loadInitialNotification();
  }

  Future<void> _loadInitialNotification() async {
    final PushNotificationPayload? payload =
        await widget.pushService.getInitialNotification();

    if (payload != null) {
      _onPushNotification(payload);
    }
  }

  void _onPushNotification(PushNotificationPayload payload) {
    if (!mounted) {
      return;
    }

    if (widget.session.status == AuthStatus.authenticated) {
      _navigateForPush(payload);
      return;
    }

    _pendingPush = payload;
  }

  void _onSessionChanged() {
    final PushNotificationPayload? pending = _pendingPush;

    if (widget.session.status == AuthStatus.authenticated && pending != null) {
      _pendingPush = null;
      _navigateForPush(pending);
    }
  }

  void _navigateForPush(PushNotificationPayload payload) {
    final String route = resolvePushRoute(
      payload: payload,
      role: widget.session.user?.role,
    );
    _router.go(route);
  }

  @override
  void dispose() {
    widget.session.removeListener(_onSessionChanged);
    unawaited(_pushSubscription?.cancel());
    _router.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: widget.settings,
      builder: (BuildContext context, Widget? child) {
        return MaterialApp.router(
          onGenerateTitle: (BuildContext context) =>
              AppLocalizations.of(context).appTitle,
          debugShowCheckedModeBanner: false,
          theme: AppTheme.light(),
          darkTheme: AppTheme.dark(),
          themeMode: widget.settings.themeMode,
          locale: widget.settings.locale,
          localizationsDelegates: AppLocalizations.localizationsDelegates,
          supportedLocales: AppLocalizations.supportedLocales,
          routerConfig: _router,
          builder: (BuildContext context, Widget? routerChild) {
            return StudyHubScope(
              session: widget.session,
              settings: widget.settings,
              services: widget.services,
              child: routerChild ?? const SizedBox.shrink(),
            );
          },
        );
      },
    );
  }
}
