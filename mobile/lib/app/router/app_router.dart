/// Маршрутизация мобильного приложения StudyHub через `go_router`.
library;

import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/session/auth_session.dart';
import '../../core/settings/app_settings.dart';
import '../../features/attendance/attendance_page.dart';
import '../../features/auth/login_page.dart';
import '../../features/auth/register_page.dart';
import '../../features/finance/finance_page.dart';
import '../../features/home/home_page.dart';
import '../../features/learning/learning_page.dart';
import '../../features/notifications/notifications_page.dart';
import '../../features/parent/wards_page.dart';
import '../../features/reviews/reviews_page.dart';
import '../../features/schedule/schedule_page.dart';
import '../../features/splash/splash_page.dart';
import '../../features/teacher/teacher_analytics_page.dart';
import '../../features/teacher/teacher_assignments_page.dart';
import '../../features/teacher/teacher_lessons_page.dart';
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
      GoRoute(
        path: '/schedule',
        builder: (BuildContext context, GoRouterState state) => SchedulePage(
          initialLessonId: state.uri.queryParameters['lessonId'],
        ),
      ),
      GoRoute(
        path: '/learning',
        builder: (BuildContext context, GoRouterState state) => LearningPage(
          initialTab: state.uri.queryParameters['tab'],
          initialAssignmentId: state.uri.queryParameters['assignmentId'],
          initialQuizId: state.uri.queryParameters['quizId'],
        ),
      ),
      GoRoute(
        path: '/attendance',
        builder: (BuildContext context, GoRouterState state) =>
            const AttendancePage(),
      ),
      GoRoute(
        path: '/finance',
        builder: (BuildContext context, GoRouterState state) =>
            const FinancePage(),
      ),
      GoRoute(
        path: '/reviews',
        builder: (BuildContext context, GoRouterState state) =>
            const ReviewsPage(),
      ),
      GoRoute(
        path: '/notifications',
        builder: (BuildContext context, GoRouterState state) =>
            const NotificationsPage(),
      ),
      GoRoute(
        path: '/wards',
        builder: (BuildContext context, GoRouterState state) =>
            const WardsPage(),
      ),
      GoRoute(
        path: '/teacher/lessons',
        builder: (BuildContext context, GoRouterState state) =>
            TeacherLessonsPage(
          initialLessonId: state.uri.queryParameters['lessonId'],
        ),
      ),
      GoRoute(
        path: '/teacher/assignments',
        builder: (BuildContext context, GoRouterState state) =>
            TeacherAssignmentsPage(
          initialAssignmentId: state.uri.queryParameters['assignmentId'],
        ),
      ),
      GoRoute(
        path: '/teacher/analytics',
        builder: (BuildContext context, GoRouterState state) =>
            const TeacherAnalyticsPage(),
      ),
    ],
  );
}
