/// Кнопка открытия настроек темы и языка в шапке экранов.
library;

import 'package:material_ui/material_ui.dart';

import '../../core/settings/app_settings.dart';
import '../../l10n/app_localizations.dart';
import 'settings_sheet.dart';

/// Иконка-кнопка настроек, открывающая нижнюю панель выбора темы и языка.
class SettingsActionButton extends StatelessWidget {
  /// Создаёт кнопку настроек.
  const SettingsActionButton({
    super.key,
    required this.settings,
  });

  /// Настройки интерфейса приложения.
  final AppSettings settings;

  @override
  Widget build(BuildContext context) {
    return IconButton(
      key: const Key('settings-button'),
      icon: const Icon(Icons.settings_outlined),
      tooltip: AppLocalizations.of(context).settingsTitle,
      onPressed: () {
        showSettingsSheet(context: context, settings: settings);
      },
    );
  }
}
