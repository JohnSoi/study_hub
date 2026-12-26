/// Сопоставление типа push-уведомления с экраном мобильного приложения.
library;

import 'push_notification_service.dart';

/// Возвращает маршрут приложения для push-уведомления с учётом роли.
String resolvePushRoute({
  required PushNotificationPayload payload,
  required String? role,
}) {
  final String type = payload.type;
  final String? entityId = payload.entityId;

  if (role == 'teacher') {
    if (type.startsWith('lesson.') ||
        type.startsWith('attendance.') ||
        type.startsWith('makeup.') ||
        type.startsWith('group.')) {
      return _routeWithQuery('/teacher/lessons', <String, String>{
        if (entityId != null && type.startsWith('lesson.'))
          'lessonId': entityId,
      });
    }

    if (type == 'assignment.graded' || type == 'quiz.published') {
      return _routeWithQuery('/teacher/assignments', <String, String>{
        if (entityId != null) 'assignmentId': entityId,
      });
    }

    return '/notifications';
  }

  if (role == 'student' || role == 'parent') {
    if (type.startsWith('lesson.') ||
        type == 'group.started' ||
        type == 'group.transfer') {
      return _routeWithQuery('/schedule', <String, String>{
        if (entityId != null) 'lessonId': entityId,
      });
    }

    if (type.startsWith('makeup.') || type == 'attendance.marked') {
      return '/attendance';
    }

    if (type.startsWith('invoice.') ||
        type == 'payment.received' ||
        type.startsWith('subscription.')) {
      return '/finance';
    }

    if (type == 'assignment.graded') {
      return _routeWithQuery('/learning', <String, String>{
        'tab': 'assignments',
        if (entityId != null) 'assignmentId': entityId,
      });
    }

    if (type == 'quiz.published') {
      return _routeWithQuery('/learning', <String, String>{
        'tab': 'quizzes',
        if (entityId != null) 'quizId': entityId,
      });
    }

    if (type == 'guardian.request' || type == 'guardian.confirmed') {
      return '/wards';
    }

    if (type == 'review.moderated' || type == 'teacher_rating.moderated') {
      return '/reviews';
    }
  }

  return '/notifications';
}

String _routeWithQuery(String path, Map<String, String> queryParameters) {
  if (queryParameters.isEmpty) {
    return path;
  }

  return Uri(path: path, queryParameters: queryParameters).toString();
}
