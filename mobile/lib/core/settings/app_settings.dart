/// Настройки интерфейса мобильного приложения: тема и язык.
library;

import 'package:flutter/foundation.dart';
import 'package:material_ui/material_ui.dart' show Locale, ThemeMode;

import '../consts.dart';
import '../storage/key_value_storage.dart';

/// Хранилище выбранных пользователем темы и языка с уведомлением слушателей.
class AppSettings extends ChangeNotifier {
  /// Создаёт настройки поверх безопасного хранилища ключ-значение.
  AppSettings({required KeyValueStorage storage}) : _storage = storage;

  final KeyValueStorage _storage;

  ThemeMode _themeMode = ThemeMode.system;
  String _localeCode = defaultLocaleCode;

  /// Выбранная тема оформления.
  ThemeMode get themeMode => _themeMode;

  /// Код языка интерфейса (`ru` или `en`).
  String get localeCode => _localeCode;

  /// Локаль для `MaterialApp`.
  Locale get locale => Locale(_localeCode);

  /// Загружает сохранённые тему и язык; при ошибке оставляет значения по умолчанию.
  Future<void> load() async {
    try {
      final String? theme = await _storage.read(themeModeStorageKey);

      if (theme == 'light') {
        _themeMode = ThemeMode.light;
      } else if (theme == 'dark') {
        _themeMode = ThemeMode.dark;
      } else {
        _themeMode = ThemeMode.system;
      }

      final String? locale = await _storage.read(localeStorageKey);

      if (locale == 'ru' || locale == 'en') {
        _localeCode = locale!;
      }
    } catch (_) {
      _themeMode = ThemeMode.system;
      _localeCode = defaultLocaleCode;
    }

    notifyListeners();
  }

  /// Устанавливает тему оформления и сохраняет её.
  Future<void> setThemeMode(ThemeMode mode) async {
    if (_themeMode == mode) {
      return;
    }

    _themeMode = mode;
    notifyListeners();
    await _saveValue(themeModeStorageKey, _themeName(mode));
  }

  /// Устанавливает язык интерфейса (`ru` или `en`) и сохраняет его.
  Future<void> setLocaleCode(String code) async {
    if ((code != 'ru' && code != 'en') || _localeCode == code) {
      return;
    }

    _localeCode = code;
    notifyListeners();
    await _saveValue(localeStorageKey, code);
  }

  Future<void> _saveValue(String key, String value) async {
    try {
      await _storage.write(key, value);
    } catch (_) {
      // Настройки интерфейса не критичны для работы приложения.
    }
  }

  String _themeName(ThemeMode mode) {
    switch (mode) {
      case ThemeMode.light:
        return 'light';
      case ThemeMode.dark:
        return 'dark';
      case ThemeMode.system:
        return 'system';
    }
  }
}
