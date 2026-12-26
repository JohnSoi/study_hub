/// Валидация полей форм входа и регистрации.
library;

import '../../core/consts.dart';
import '../../l10n/app_localizations.dart';

final RegExp _emailPattern = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

/// Проверяет корректность email-адреса после обрезки пробелов.
bool isValidEmail(String value) => _emailPattern.hasMatch(value.trim());

/// Проверяет длину пароля в пределах политики StudyHub.
bool isValidPassword(String value) =>
    value.length >= passwordMinLength && value.length <= passwordMaxLength;

/// Валидирует email для `TextFormField` и возвращает локализованную ошибку.
String? validateEmailField(String? value, AppLocalizations l10n) {
  final String email = (value ?? '').trim();

  if (email.isEmpty) {
    return l10n.validationRequired;
  }

  if (!isValidEmail(email)) {
    return l10n.validationEmailInvalid;
  }

  return null;
}

/// Валидирует пароль для `TextFormField` и возвращает локализованную ошибку.
String? validatePasswordField(String? value, AppLocalizations l10n) {
  final String password = value ?? '';

  if (password.isEmpty) {
    return l10n.validationRequired;
  }

  if (!isValidPassword(password)) {
    return l10n.validationPasswordShort;
  }

  return null;
}

/// Валидирует полное имя для `TextFormField`.
String? validateFullNameField(String? value, AppLocalizations l10n) {
  final String fullName = (value ?? '').trim();

  if (fullName.isEmpty) {
    return l10n.validationRequired;
  }

  return null;
}
