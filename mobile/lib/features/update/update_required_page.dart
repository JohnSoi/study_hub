/// Экран обязательного обновления приложения при устаревшей версии.
library;

import 'package:material_ui/material_ui.dart';

import '../../l10n/app_localizations.dart';

/// Экран с требованием обновить StudyHub до минимальной версии.
class UpdateRequiredPage extends StatelessWidget {
  /// Создаёт экран обязательного обновления.
  const UpdateRequiredPage({
    super.key,
    required this.minVersion,
    required this.currentVersion,
  });

  /// Минимально допустимая версия приложения с backend.
  final String minVersion;

  /// Текущая версия приложения.
  final String currentVersion;

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final ColorScheme colors = Theme.of(context).colorScheme;
    final TextTheme textTheme = Theme.of(context).textTheme;

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Icons.system_update_alt_outlined,
                      size: 72, color: colors.primary),
                  const SizedBox(height: 20),
                  Text(
                    l10n.updateTitle,
                    style: textTheme.headlineSmall
                        ?.copyWith(fontWeight: FontWeight.w700),
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 12),
                  Text(
                    l10n.updateMessage(minVersion, currentVersion),
                    style: textTheme.bodyLarge,
                    textAlign: TextAlign.center,
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
