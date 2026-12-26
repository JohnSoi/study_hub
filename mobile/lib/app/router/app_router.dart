/// Маршрутизация мобильного приложения StudyHub через `go_router`.
library;

import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/session/auth_session.dart';
import '../../core/settings/app_settings.dart';
import '../../features/auth/login_page.dart';
import '../../features/auth/register_page.dart';
import '../../features/home/home_page.dart';
import '../../features/splash/splash_page.dart';
import '../../features/update/update_required_page.dart';

/// Создаёт конфигурацию маршрутов с редиректами по статусу сессии.
GoRouter createAppRouter({
  required AuthSession session,
  required AppSettings settings,
}) {
  return GoRouter(
    initialLocation: '/splash',
    refreshListenable: session,
    redirect: (BuildContext context, GoRouterState state) {
      final String location = state.matchedLocation;

      switch (session.status) {
        case AuthStatus.initializing:
          return location == '/splash' ? null : '/splash';
        case AuthStatus.updateRequired:
          return location == '/update' ? null : '/update';
        case AuthStatus.authenticated:
          if (location == '/splash' ||
              location == '/update' ||
              location == '/login' ||
              location == '/register') {
            return '/home';
          }

          return null;
        case AuthStatus.unauthenticated:
          if (location == '/login' || location == '/register') {
            return null;
          }

          return '/login';
      }
    },
    routes: [
      GoRoute(
        path: '/splash',
        builder: (BuildContext context, GoRouterState state) =>
            const SplashPage(),
      ),
      GoRoute(
        path: '/update',
        builder: (BuildContext context, GoRouterState state) =>
            UpdateRequiredPage(
          minVersion: session.minRequiredVersion ?? session.appVersion,
          currentVersion: session.appVersion,
        ),
      ),
      GoRoute(
        path: '/login',
        builder: (BuildContext context, GoRouterState state) => LoginPage(
          session: session,
          settings: settings,
        ),
      ),
      GoRoute(
        path: '/register',
        builder: (BuildContext context, GoRouterState state) => RegisterPage(
          session: session,
          settings: settings,
        ),
      ),
      GoRoute(
        path: '/home',
        builder: (BuildContext context, GoRouterState state) => HomePage(
          session: session,
          settings: settings,
        ),
      ),
    ],
  );
}
