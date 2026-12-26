/// Форматирование дат, времени и денежных сумм для интерфейса.
library;

import 'package:intl/intl.dart';

import '../consts.dart';

const Map<String, String> _currencySymbols = <String, String>{
  'RUB': '₽',
  'USD': '\$',
  'EUR': '€',
  'KZT': '₸',
  'GBP': '£',
};

/// Форматирует дату и время в локали пользователя.
String formatDateTime(DateTime value, String localeCode) {
  return DateFormat('dd.MM.yyyy HH:mm', localeCode).format(value.toLocal());
}

/// Форматирует дату (без времени) в локали пользователя.
String formatDate(DateTime value, String localeCode) {
  return DateFormat('dd.MM.yyyy', localeCode).format(value.toLocal());
}

/// Форматирует время занятия в локали пользователя.
String formatTime(DateTime value, String localeCode) {
  return DateFormat('HH:mm', localeCode).format(value.toLocal());
}

/// Форматирует сумму в минорных единицах с символом валюты.
String formatMoney(int amountMinor, String currency, String localeCode) {
  final String symbol = _currencySymbols[currency] ?? currency;
  final NumberFormat format = NumberFormat.currency(
    locale: localeCode,
    symbol: symbol,
    decimalDigits: 2,
  );

  return format.format(amountMinor / 100);
}

/// Форматирует значение даты в виде `YYYY-MM-DD` для календарных запросов.
String formatIsoDate(DateTime value) {
  final String month = value.month.toString().padLeft(2, '0');
  final String day = value.day.toString().padLeft(2, '0');

  return '${value.year.toString().padLeft(4, '0')}-$month-$day';
}

/// Форматирует дробный процент или среднее значение до двух знаков.
String formatPercent(num? value, String localeCode) {
  final num normalized = value ?? 0;

  if (value == null) {
    return '—';
  }

  final NumberFormat format = NumberFormat.decimalPatternDigits(
    locale: localeCode,
    decimalDigits: 2,
  );

  return '${format.format(normalized)}%';
}

/// Форматирует числовое среднее или оценку с точностью до двух знаков.
String formatAverage(num? value, String localeCode) {
  if (value == null) {
    return '—';
  }

  return NumberFormat.decimalPatternDigits(locale: localeCode, decimalDigits: 2)
      .format(value);
}

/// Возвращает локаль форматирования, поддерживаемую приложением.
String normalizeLocaleCode(String? code) {
  return code == 'en' ? 'en' : defaultLocaleCode;
}
