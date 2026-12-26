/// Генерация и хранение уникального идентификатора устройства.
library;

import 'dart:math';

/// Генерирует UUID v4 для регистрации устройства на backend.
///
/// Использует криптостойкий генератор случайных чисел и не требует
/// дополнительных зависимостей.
String generateDeviceId() {
  final Random random = Random.secure();
  final List<int> bytes = List<int>.generate(16, (_) => random.nextInt(256));
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  final String hex =
      bytes.map((int byte) => byte.toRadixString(16).padLeft(2, '0')).join();

  return '${hex.substring(0, 8)}-${hex.substring(8, 12)}-${hex.substring(12, 16)}-'
      '${hex.substring(16, 20)}-${hex.substring(20)}';
}
