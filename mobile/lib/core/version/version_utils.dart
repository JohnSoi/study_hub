/// Утилиты сравнения семантических версий приложения.
library;

/// Утилиты сравнения версий вида `major.minor.patch`.
class VersionUtils {
  /// Сравнивает две версии без учёта суффиксов сборки.
  ///
  /// Возвращает отрицательное число, если [current] ниже [minimum], ноль при
  /// равенстве и положительное, если версия выше.
  static int compare(String current, String minimum) {
    final List<int> left = _parse(current);
    final List<int> right = _parse(minimum);
    final int length = left.length > right.length ? left.length : right.length;

    for (int index = 0; index < length; index += 1) {
      final int a = index < left.length ? left[index] : 0;
      final int b = index < right.length ? right[index] : 0;

      if (a != b) {
        return a.compareTo(b);
      }
    }

    return 0;
  }

  /// Проверяет, что текущая версия ниже минимально допустимой.
  static bool isLower(String current, String minimum) =>
      compare(current, minimum) < 0;

  static List<int> _parse(String value) {
    final String mainPart = value.split('+').first.split('-').first;
    final List<int> parts = <int>[];

    for (final String segment in mainPart.split('.')) {
      final int value =
          int.tryParse(segment.replaceAll(RegExp(r'[^0-9]'), '')) ?? 0;
      parts.add(value);
    }

    return parts;
  }
}
