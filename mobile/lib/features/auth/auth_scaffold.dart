/// Общий каркас экранов входа и регистрации.
library;

import 'package:material_ui/material_ui.dart';

import '../../core/settings/app_settings.dart';
import '../settings/settings_action_button.dart';

/// Экран с шапкой настроек и центрированным содержимым формы.
class AuthScaffold extends StatelessWidget {
  /// Создаёт каркас экрана аутентификации.
  const AuthScaffold({
    super.key,
    required this.settings,
    required this.child,
  });

  /// Настройки интерфейса для кнопки в шапке.
  final AppSettings settings;

  /// Содержимое формы.
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        actions: [
          SettingsActionButton(settings: settings),
        ],
      ),
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(20, 8, 20, 32),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: child,
            ),
          ),
        ),
      ),
    );
  }
}
