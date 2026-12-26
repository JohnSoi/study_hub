/// Домашний экран аутентифицированного пользователя мобильного приложения.
library;

import 'package:material_ui/material_ui.dart';

import '../../core/api/app_models.dart';
import '../../core/session/auth_session.dart';
import '../../core/settings/app_settings.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';
import 'role_label.dart';

/// Экран приветствия пользователя с ролью и выходом из аккаунта.
class HomePage extends StatefulWidget {
  /// Создаёт домашний экран.
  const HomePage({
    super.key,
    required this.session,
    required this.settings,
  });

  /// Контроллер сессии.
  final AuthSession session;

  /// Настройки интерфейса.
  final AppSettings settings;

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  bool _loggingOut = false;

  Future<void> _confirmLogout() async {
    if (_loggingOut) {
      return;
    }

    final bool? confirmed = await showDialog<bool>(
      context: context,
      builder: (BuildContext dialogContext) {
        final AppLocalizations dialogL10n = AppLocalizations.of(dialogContext);

        return AlertDialog(
          title: Text(dialogL10n.logoutConfirmTitle),
          content: Text(dialogL10n.logoutConfirmMessage),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(dialogContext).pop(false),
              child: Text(dialogL10n.cancel),
            ),
            FilledButton(
              key: const Key('logout-confirm'),
              onPressed: () => Navigator.of(dialogContext).pop(true),
              child: Text(dialogL10n.confirmLogout),
            ),
          ],
        );
      },
    );

    if (!mounted || confirmed != true) {
      return;
    }

    setState(() {
      _loggingOut = true;
    });

    try {
      await widget.session.logout();
    } finally {
      if (mounted) {
        setState(() {
          _loggingOut = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final TextTheme textTheme = Theme.of(context).textTheme;

    return Scaffold(
      appBar: AppBar(
        title: Text(AppLocalizations.of(context).homeTitle),
        actions: [
          SettingsActionButton(settings: widget.settings),
        ],
      ),
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 440),
              child: ListenableBuilder(
                listenable: widget.session,
                builder: (BuildContext context, Widget? child) {
                  final AppLocalizations l10n = AppLocalizations.of(context);
                  final AppUser? user = widget.session.user;

                  return Card(
                    elevation: 0,
                    color: colors.surfaceContainerLow,
                    child: Padding(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          CircleAvatar(
                            radius: 36,
                            backgroundColor: colors.primaryContainer,
                            child: Icon(
                              Icons.person_outline,
                              size: 36,
                              color: colors.onPrimaryContainer,
                            ),
                          ),
                          const SizedBox(height: 16),
                          Text(
                            l10n.welcome(user?.fullName ?? ''),
                            style: textTheme.headlineSmall
                                ?.copyWith(fontWeight: FontWeight.w700),
                            textAlign: TextAlign.center,
                          ),
                          const SizedBox(height: 8),
                          Text(
                            l10n.homeSubtitle,
                            style: textTheme.bodyMedium
                                ?.copyWith(color: colors.onSurfaceVariant),
                            textAlign: TextAlign.center,
                          ),
                          const SizedBox(height: 16),
                          Wrap(
                            alignment: WrapAlignment.center,
                            spacing: 8,
                            runSpacing: 8,
                            children: [
                              Chip(
                                avatar:
                                    const Icon(Icons.badge_outlined, size: 18),
                                label: Text(
                                  '${l10n.roleLabel}: ${localizeRole(l10n, user?.role ?? '')}',
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 24),
                          SizedBox(
                            height: 48,
                            child: OutlinedButton.icon(
                              key: const Key('home-logout'),
                              onPressed: _loggingOut ? null : _confirmLogout,
                              icon: _loggingOut
                                  ? const SizedBox(
                                      width: 18,
                                      height: 18,
                                      child: CircularProgressIndicator(
                                          strokeWidth: 2),
                                    )
                                  : const Icon(Icons.logout),
                              label: Text(l10n.logout),
                            ),
                          ),
                        ],
                      ),
                    ),
                  );
                },
              ),
            ),
          ),
        ),
      ),
    );
  }
}
