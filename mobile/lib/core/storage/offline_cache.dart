/// Локальный офлайн-кэш ответов API на основе безопасного хранилища.
library;

import 'dart:convert';

import 'package:built_value/serializer.dart';
import 'package:studyhub_api/studyhub_api.dart' show standardSerializers;

import '../consts.dart';
import 'key_value_storage.dart';

/// Результат чтения одиночного значения из кэша.
class CachedValue<T> {
  /// Создаёт результат чтения кэша.
  const CachedValue({required this.found, this.value});

  /// `true`, если запись найдена и успешно разобрана.
  final bool found;

  /// Значение записи или `null`, если оно было закэшировано как отсутствующее.
  final T? value;
}

/// Сохраняет и читает JSON-представления сгенерированных моделей API.
class OfflineCache {
  /// Создаёт кэш поверх [KeyValueStorage].
  OfflineCache({required KeyValueStorage storage}) : _storage = storage;

  final KeyValueStorage _storage;

  /// Сохраняет список моделей под ключом [key].
  Future<void> writeModels<T>(
    String key,
    List<T> items,
    FullType itemType,
  ) async {
    try {
      final List<dynamic> payload = items
          .map((T item) =>
              standardSerializers.serialize(item, specifiedType: itemType))
          .toList();

      await _write(key, jsonEncode(payload));
    } catch (_) {
      // Ошибка кэширования не должна ломать онлайн-запрос.
    }
  }

  /// Читает список моделей по ключу [key] или возвращает `null`.
  Future<List<T>?> readModels<T>(String key, FullType itemType) async {
    try {
      final String? raw = await _storage.read(_storageKey(key));

      if (raw == null || raw.isEmpty) {
        return null;
      }

      final dynamic decoded = jsonDecode(raw);
      final List<dynamic> list =
          decoded is List<dynamic> ? decoded : <dynamic>[];

      return list
          .map((dynamic item) => standardSerializers.deserialize(item,
              specifiedType: itemType) as T)
          .toList();
    } catch (_) {
      return null;
    }
  }

  /// Сохраняет одиночную модель или маркер отсутствия (`null`).
  Future<void> writeModel<T>(
    String key,
    T? item,
    FullType itemType,
  ) async {
    try {
      final String raw = item == null
          ? 'null'
          : jsonEncode(
              standardSerializers.serialize(item, specifiedType: itemType));

      await _write(key, raw);
    } catch (_) {
      // Ошибка кэширования не должна ломать онлайн-запрос.
    }
  }

  /// Читает одиночную модель и различает отсутствие ключа и закэшированный `null`.
  Future<CachedValue<T>> readModel<T>(String key, FullType itemType) async {
    try {
      final String? raw = await _storage.read(_storageKey(key));

      if (raw == null || raw.isEmpty) {
        return CachedValue<T>(found: false);
      }

      if (raw == 'null') {
        return CachedValue<T>(found: true);
      }

      final dynamic decoded = jsonDecode(raw);
      final T value = standardSerializers.deserialize(decoded,
          specifiedType: itemType) as T;

      return CachedValue<T>(found: true, value: value);
    } catch (_) {
      return CachedValue<T>(found: false);
    }
  }

  /// Удаляет все записи кэша (например, при выходе из аккаунта).
  Future<void> clearAll() async {
    try {
      final List<String> keys = await _readIndex();
      final Set<String> storedKeys = <String>{...keys, offlineCacheIndexKey};

      for (final String key in storedKeys) {
        await _storage.delete(key);
      }
    } catch (_) {
      // Очистка кэша не должна препятствовать выходу.
    }
  }

  Future<void> _write(String key, String value) async {
    final String storageKey = _storageKey(key);
    await _storage.write(storageKey, value);

    final List<String> index = await _readIndex();

    if (!index.contains(storageKey)) {
      index.add(storageKey);
      await _storage.write(offlineCacheIndexKey, jsonEncode(index));
    }
  }

  Future<List<String>> _readIndex() async {
    try {
      final String? raw = await _storage.read(offlineCacheIndexKey);

      if (raw == null || raw.isEmpty) {
        return <String>[];
      }

      final dynamic decoded = jsonDecode(raw);

      if (decoded is List<dynamic>) {
        return decoded.whereType<String>().toList();
      }
    } catch (_) {
      // Повреждённый индекс игнорируется.
    }

    return <String>[];
  }

  String _storageKey(String key) => '$offlineCachePrefix$key';
}
