/// Приём push-уведомлений FCM и извлечение безопасных данных перехода.
library;

import 'dart:async';

import 'package:firebase_messaging/firebase_messaging.dart';

import '../config/app_config.dart';

/// Безопасная полезная нагрузка push-перехода: тип события и UUID сущности.
class PushNotificationPayload {
  /// Создаёт payload перехода.
  const PushNotificationPayload({required this.type, this.entityId});

  /// Извлекает payload из data-словаря FCM-сообщения.
  ///
  /// Возвращает `null`, если в данных нет типа события.
  static PushNotificationPayload? fromData(Map<String, dynamic> data) {
    final dynamic rawType = data['type'];
    final dynamic rawEntityId = data['entity_id'];

    if (rawType is! String || rawType.isEmpty) {
      return null;
    }

    return PushNotificationPayload(
      type: rawType,
      entityId:
          rawEntityId is String && rawEntityId.isNotEmpty ? rawEntityId : null,
    );
  }

  /// Тип доменного события (`lesson.reminder`, `assignment.graded` и т. д.).
  final String type;

  /// UUID связанной сущности, если передан.
  final String? entityId;

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        other is PushNotificationPayload &&
            other.type == type &&
            other.entityId == entityId;
  }

  @override
  int get hashCode => Object.hash(type, entityId);

  @override
  String toString() => 'PushNotificationPayload($type, entityId=$entityId)';
}

/// Источник push-переходов для приложения.
abstract class PushNotificationService {
  /// Поток уведомлений, по которым нужно открыть соответствующий экран.
  Stream<PushNotificationPayload> get onNotification;

  /// Начальное уведомление, запустившее приложение, или `null`.
  Future<PushNotificationPayload?> getInitialNotification();
}

/// Заглушка push-переходов для тестов и сборок без FCM.
class NoopPushNotificationService implements PushNotificationService {
  /// Создаёт пустой источник push-переходов.
  const NoopPushNotificationService();

  @override
  Stream<PushNotificationPayload> get onNotification =>
      const Stream<PushNotificationPayload>.empty();

  @override
  Future<PushNotificationPayload?> getInitialNotification() async => null;
}

/// Источник push-переходов Firebase Cloud Messaging.
///
/// При выключенном [AppConfig.fcmEnabled] и при ошибках Firebase возвращает
/// пустой поток и `null`, не блокируя запуск приложения.
class FcmPushNotificationService implements PushNotificationService {
  /// Создаёт FCM-источник уведомлений.
  FcmPushNotificationService();

  PushNotificationPayload? _payloadFromMessage(RemoteMessage message) {
    return PushNotificationPayload.fromData(message.data);
  }

  @override
  Stream<PushNotificationPayload> get onNotification {
    if (!AppConfig.fcmEnabled) {
      return const Stream<PushNotificationPayload>.empty();
    }

    try {
      final Stream<PushNotificationPayload> opened = FirebaseMessaging
          .onMessageOpenedApp
          .map(_payloadFromMessage)
          .where((PushNotificationPayload? payload) => payload != null)
          .cast<PushNotificationPayload>();
      final Stream<PushNotificationPayload> foreground = FirebaseMessaging
          .onMessage
          .map(_payloadFromMessage)
          .where((PushNotificationPayload? payload) => payload != null)
          .cast<PushNotificationPayload>();

      return _mergeStreams(opened, foreground);
    } catch (_) {
      return const Stream<PushNotificationPayload>.empty();
    }
  }

  @override
  Future<PushNotificationPayload?> getInitialNotification() async {
    if (!AppConfig.fcmEnabled) {
      return null;
    }

    try {
      final RemoteMessage? message =
          await FirebaseMessaging.instance.getInitialMessage();

      return message == null ? null : _payloadFromMessage(message);
    } catch (_) {
      return null;
    }
  }

  Stream<T> _mergeStreams<T>(Stream<T> first, Stream<T> second) {
    late final StreamController<T> controller;
    StreamSubscription<T>? firstSubscription;
    StreamSubscription<T>? secondSubscription;

    controller = StreamController<T>(
      onListen: () {
        firstSubscription = first.listen(
          controller.add,
          onError: controller.addError,
          onDone: controller.close,
        );
        secondSubscription = second.listen(
          controller.add,
          onError: controller.addError,
          onDone: controller.close,
        );
      },
      onCancel: () async {
        await firstSubscription?.cancel();
        await secondSubscription?.cancel();
      },
    );

    return controller.stream;
  }
}
