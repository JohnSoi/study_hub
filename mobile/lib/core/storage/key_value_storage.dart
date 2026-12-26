/// Хранилище ключ-значение для токенов, идентификатора устройства и настроек.
library;

import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Абстрактное безопасное хранилище строковых значений.
abstract class KeyValueStorage {
  /// Читает значение по ключу или возвращает `null`.
  Future<String?> read(String key);

  /// Сохраняет строковое значение по ключу.
  Future<void> write(String key, String value);

  /// Удаляет значение по ключу.
  Future<void> delete(String key);
}

/// Реализация [KeyValueStorage] поверх `flutter_secure_storage`.
class SecureKeyValueStorage implements KeyValueStorage {
  SecureKeyValueStorage({FlutterSecureStorage? storage})
      : _storage = storage ?? const FlutterSecureStorage();

  final FlutterSecureStorage _storage;

  @override
  Future<String?> read(String key) => _storage.read(key: key);

  @override
  Future<void> write(String key, String value) =>
      _storage.write(key: key, value: value);

  @override
  Future<void> delete(String key) => _storage.delete(key: key);
}
