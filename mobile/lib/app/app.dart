/// Корневой виджет мобильного приложения StudyHub.
library;

import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../core/session/auth_session.dart';
import '../core/settings/app_settings.dart';
import '../core/theme/app_theme.dart';
import '../l10n/app_localizations.dart';
import 'router/app_router.dart';

/// Корневой `MaterialApp.router` с темами, локализациями и маршрутизацией.
class StudyHubApp extends StatefulWidget {
  /// Создаёт корневой виджет приложения.
  const StudyHubApp({
    super.key,
    required this.session,
    required this.settings,
  });

  /// Контроллер сессии пользователя.
  final AuthSession session;

  /// Настройки темы и языка.
  final AppSettings settings;

  @override
  State<StudyHubApp> createState() => _StudyHubAppState();
}

class _StudyHubAppState extends State<StudyHubApp> {
  late final GoRouter _router;

  @override
  void initState() {
    super.initState();
    _router = createAppRouter(
      session: widget.session,
      settings: widget.settings,
    );
  }

  @override
  void dispose() {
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
        );
      },
    );
  }
}
