/// Модульные тесты сравнения версий, генерации `device_id` и валидаторов.
library;

import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart' show Locale;
import 'package:studyhub_mobile/core/device/device_id.dart';
import 'package:studyhub_mobile/core/version/version_utils.dart';
import 'package:studyhub_mobile/features/auth/auth_validators.dart';
import 'package:studyhub_mobile/l10n/app_localizations.dart';

void main() {
  group('VersionUtils', () {
    test('сравнивает основные, минорные и патч-версии', () {
      expect(VersionUtils.compare('0.1.0', '0.1.0'), 0);
      expect(VersionUtils.isLower('0.1.0', '0.2.0'), isTrue);
      expect(VersionUtils.isLower('1.0.0', '0.9.9'), isFalse);
      expect(VersionUtils.compare('1.2.10', '1.2.9'), greaterThan(0));
      expect(VersionUtils.compare('2', '2.0.0'), 0);
    });

    test('игнорирует суффиксы сборки и префиксы', () {
      expect(VersionUtils.compare('1.2.3+45', '1.2.3'), 0);
      expect(VersionUtils.compare('v1.2.3', '1.2.3'), 0);
      expect(VersionUtils.isLower('1.2.3-beta', '1.2.3'), isFalse);
    });
  });

  group('generateDeviceId', () {
    final RegExp uuidV4 = RegExp(
        r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$');

    test('возвращает UUID v4', () {
      expect(uuidV4.hasMatch(generateDeviceId()), isTrue);
    });

    test('генерирует разные идентификаторы', () {
      expect(generateDeviceId(), isNot(generateDeviceId()));
    });
  });

  group('auth_validators', () {
    late AppLocalizations en;
    late AppLocalizations ru;

    setUp(() async {
      en = await AppLocalizations.delegate.load(const Locale('en'));
      ru = await AppLocalizations.delegate.load(const Locale('ru'));
    });

    test('проверяет email и возвращает локализованные ошибки', () {
      expect(isValidEmail('student@example.com'), isTrue);
      expect(isValidEmail(' student@example.com '), isTrue);
      expect(isValidEmail('invalid-email'), isFalse);
      expect(validateEmailField('', en), en.validationRequired);
      expect(validateEmailField('invalid', en), en.validationEmailInvalid);
      expect(validateEmailField('bad', ru), ru.validationEmailInvalid);
      expect(validateEmailField('ok@example.com', ru), isNull);
    });

    test('проверяет длину пароля 15–128 символов', () {
      expect(isValidPassword('short-password'), isFalse);
      expect(isValidPassword('123456789012345'), isTrue);
      expect(isValidPassword('x' * 128), isTrue);
      expect(isValidPassword('x' * 129), isFalse);
      expect(validatePasswordField('', en), en.validationRequired);
      expect(validatePasswordField('short', ru), ru.validationPasswordShort);
      expect(validatePasswordField('123456789012345', en), isNull);
    });

    test('проверяет полное имя', () {
      expect(validateFullNameField('   ', en), en.validationRequired);
      expect(validateFullNameField('Иван Иванов', en), isNull);
    });
  });
}
