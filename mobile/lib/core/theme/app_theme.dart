/// Светлая и тёмная темы Material 3 мобильного приложения StudyHub.
library;

import 'package:material_ui/material_ui.dart';

/// Фабрика тем оформления приложения.
class AppTheme {
  static const Color _seedColor = Color(0xFF4F46E5);

  /// Создаёт светлую тему StudyHub.
  static ThemeData light() {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.light,
      colorScheme: ColorScheme.fromSeed(
        seedColor: _seedColor,
        brightness: Brightness.light,
      ),
    );
  }

  /// Создаёт тёмную тему StudyHub.
  static ThemeData dark() {
    return ThemeData(
      useMaterial3: true,
      brightness: Brightness.dark,
      colorScheme: ColorScheme.fromSeed(
        seedColor: _seedColor,
        brightness: Brightness.dark,
      ),
    );
  }
}
