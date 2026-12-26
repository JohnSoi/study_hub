/// Домашний экран аутентифицированного пользователя мобильного приложения.
library;

import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../core/api/app_models.dart';
import '../../core/session/auth_session.dart';
import '../../core/settings/app_settings.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';
import 'role_label.dart';

class _HomeTileData {
  const _HomeTileData({
    required this.route,
    required this.icon,
    required this.title,
  });

  final String route;
  final IconData icon;
  final String title;
}

/// Экран приветствия с ролевыми разделами и выходом из аккаунта.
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

  List<_HomeTileData> _tilesForRole(AppLocalizations l10n, String role) {
    switch (role) {
      case 'student':
        return <_HomeTileData>[
          _HomeTileData(
              route: '/schedule',
              icon: Icons.calendar_month_outlined,
              title: l10n.homeSectionSchedule),
          _HomeTileData(
              route: '/learning',
              icon: Icons.menu_book_outlined,
              title: l10n.homeSectionLearning),
          _HomeTileData(
            route: '/attendance',
            icon: Icons.fact_check_outlined,
            title: l10n.homeSectionAttendance,
          ),
          _HomeTileData(
              route: '/finance',
              icon: Icons.account_balance_wallet_outlined,
              title: l10n.homeSectionFinance),
          _HomeTileData(
              route: '/reviews',
              icon: Icons.star_outline,
              title: l10n.homeSectionReviews),
          _HomeTileData(
              route: '/notifications',
              icon: Icons.notifications_outlined,
              title: l10n.homeSectionNotifications),
          _HomeTileData(
              route: '/wards',
              icon: Icons.family_restroom_outlined,
              title: l10n.homeSectionFamily),
        ];
      case 'parent':
        return <_HomeTileData>[
          _HomeTileData(
              route: '/wards',
              icon: Icons.family_restroom_outlined,
              title: l10n.homeSectionWards),
          _HomeTileData(
              route: '/schedule',
              icon: Icons.calendar_month_outlined,
              title: l10n.homeSectionSchedule),
          _HomeTileData(
            route: '/attendance',
            icon: Icons.fact_check_outlined,
            title: l10n.homeSectionAttendance,
          ),
          _HomeTileData(
              route: '/finance',
              icon: Icons.account_balance_wallet_outlined,
              title: l10n.homeSectionFinance),
          _HomeTileData(
              route: '/notifications',
              icon: Icons.notifications_outlined,
              title: l10n.homeSectionNotifications),
        ];
      case 'teacher':
        return <_HomeTileData>[
          _HomeTileData(
              route: '/schedule',
              icon: Icons.calendar_month_outlined,
              title: l10n.homeSectionSchedule),
          _HomeTileData(
            route: '/teacher/lessons',
            icon: Icons.co_present_outlined,
            title: l10n.homeSectionTeacherLessons,
          ),
          _HomeTileData(
            route: '/teacher/assignments',
            icon: Icons.assignment_turned_in_outlined,
            title: l10n.homeSectionTeacherAssignments,
          ),
          _HomeTileData(
              route: '/teacher/analytics',
              icon: Icons.insights_outlined,
              title: l10n.homeSectionTeacherAnalytics),
          _HomeTileData(
              route: '/notifications',
              icon: Icons.notifications_outlined,
              title: l10n.homeSectionNotifications),
        ];
      default:
        return <_HomeTileData>[
          _HomeTileData(
              route: '/schedule',
              icon: Icons.calendar_month_outlined,
              title: l10n.homeSectionSchedule),
          _HomeTileData(
              route: '/notifications',
              icon: Icons.notifications_outlined,
              title: l10n.homeSectionNotifications),
        ];
    }
  }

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
          ListenableBuilder(
            listenable: widget.session,
            builder: (BuildContext context, Widget? child) {
              return IconButton(
                key: const Key('home-logout'),
                tooltip: AppLocalizations.of(context).logout,
                onPressed: _loggingOut ? null : _confirmLogout,
                icon: _loggingOut
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(strokeWidth: 2))
                    : const Icon(Icons.logout),
              );
            },
          ),
        ],
      ),
      body: SafeArea(
        child: ListenableBuilder(
          listenable: widget.session,
          builder: (BuildContext context, Widget? child) {
            final AppLocalizations l10n = AppLocalizations.of(context);
            final AppUser? user = widget.session.user;
            final List<_HomeTileData> tiles =
                _tilesForRole(l10n, user?.role ?? '');

            return ListView(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 32),
              children: [
                Card(
                  elevation: 0,
                  color: colors.surfaceContainerLow,
                  child: Padding(
                    padding: const EdgeInsets.all(20),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Row(
                          children: [
                            CircleAvatar(
                              radius: 28,
                              backgroundColor: colors.primaryContainer,
                              child: Icon(
                                Icons.person_outline,
                                size: 28,
                                color: colors.onPrimaryContainer,
                              ),
                            ),
                            const SizedBox(width: 16),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    l10n.welcome(user?.fullName ?? ''),
                                    style: textTheme.titleLarge
                                        ?.copyWith(fontWeight: FontWeight.w700),
                                  ),
                                  const SizedBox(height: 6),
                                  Text(
                                    l10n.homeSubtitle,
                                    style: textTheme.bodyMedium?.copyWith(
                                        color: colors.onSurfaceVariant),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Align(
                          alignment: Alignment.centerLeft,
                          child: Chip(
                            avatar: const Icon(Icons.badge_outlined, size: 18),
                            label: Text(
                              '${l10n.roleLabel}: ${localizeRole(l10n, user?.role ?? '')}',
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                ...tiles.map(
                  (_HomeTileData tile) => Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Card(
                      elevation: 0,
                      color: colors.surfaceContainerLow,
                      child: ListTile(
                        key: Key('home-tile-${tile.route}'),
                        leading: Icon(tile.icon, color: colors.primary),
                        title: Text(tile.title),
                        trailing: const Icon(Icons.chevron_right),
                        onTap: () => context.push(tile.route),
                      ),
                    ),
                  ),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}
