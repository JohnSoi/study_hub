/// Нижняя панель настроек темы и языка интерфейса.
library;

import 'package:material_ui/material_ui.dart';

import '../../core/settings/app_settings.dart';
import '../../l10n/app_localizations.dart';

/// Показывает модальную панель выбора темы и языка.
Future<void> showSettingsSheet({
  required BuildContext context,
  required AppSettings settings,
}) {
  return showModalBottomSheet<void>(
    context: context,
    showDragHandle: true,
    builder: (BuildContext sheetContext) {
      return ListenableBuilder(
        listenable: settings,
        builder: (BuildContext context, Widget? child) {
          final AppLocalizations l10n = AppLocalizations.of(context);

          return SafeArea(
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    l10n.settingsTitle,
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  const SizedBox(height: 16),
                  Text(
                    l10n.settingsTheme,
                    style: Theme.of(context).textTheme.titleSmall,
                  ),
                  const SizedBox(height: 8),
                  SizedBox(
                    width: double.infinity,
                    child: SegmentedButton<ThemeMode>(
                      expandedInsets: EdgeInsets.zero,
                      segments: [
                        ButtonSegment<ThemeMode>(
                          value: ThemeMode.system,
                          label: Text(l10n.themeSystem),
                        ),
                        ButtonSegment<ThemeMode>(
                          value: ThemeMode.light,
                          label: Text(l10n.themeLight),
                        ),
                        ButtonSegment<ThemeMode>(
                          value: ThemeMode.dark,
                          label: Text(l10n.themeDark),
                        ),
                      ],
                      selected: <ThemeMode>{settings.themeMode},
                      onSelectionChanged: (Set<ThemeMode> selected) {
                        settings.setThemeMode(selected.first);
                      },
                    ),
                  ),
                  const SizedBox(height: 20),
                  Text(
                    l10n.settingsLanguage,
                    style: Theme.of(context).textTheme.titleSmall,
                  ),
                  const SizedBox(height: 8),
                  SizedBox(
                    width: double.infinity,
                    child: SegmentedButton<String>(
                      expandedInsets: EdgeInsets.zero,
                      segments: [
                        ButtonSegment<String>(
                          value: 'ru',
                          label: Text(l10n.languageRussian),
                        ),
                        ButtonSegment<String>(
                          value: 'en',
                          label: Text(l10n.languageEnglish),
                        ),
                      ],
                      selected: <String>{settings.localeCode},
                      onSelectionChanged: (Set<String> selected) {
                        settings.setLocaleCode(selected.first);
                      },
                    ),
                  ),
                ],
              ),
            ),
          );
        },
      );
    },
  );
}
