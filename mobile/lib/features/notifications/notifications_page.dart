/// Экран уведомлений: лента событий и настройки каналов.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';

/// Показывает ленту уведомлений и позволяет управлять предпочтениями.
class NotificationsPage extends StatefulWidget {
  /// Создаёт экран уведомлений.
  const NotificationsPage({super.key});

  @override
  State<NotificationsPage> createState() => _NotificationsPageState();
}

class _NotificationsPageState extends State<NotificationsPage> {
  bool _started = false;
  bool _loading = true;
  Object? _error;
  Object? _actionError;
  List<generated.NotificationResponse> _notifications =
      <generated.NotificationResponse>[];
  List<generated.NotificationPreferenceResponse> _preferences =
      <generated.NotificationPreferenceResponse>[];
  String? _updatingKey;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _load();
    }
  }

  Future<void> _load() async {
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.NotificationResponse> notifications =
          await scope.services.notifications.getNotifications(limit: 50);
      final List<generated.NotificationPreferenceResponse> preferences =
          await scope.services.notifications.getPreferences();

      if (!mounted) {
        return;
      }

      setState(() {
        _notifications = notifications;
        _preferences = preferences;
        _loading = false;
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loading = false;
        });
      }
    }
  }

  Future<void> _togglePreference(
      generated.NotificationPreferenceResponse item, bool enabled) async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String channel = notificationChannelWire(item.channel);
    final String key = '${item.eventType}:$channel';

    setState(() {
      _updatingKey = key;
      _actionError = null;
    });

    try {
      final List<generated.NotificationPreferenceResponse> updated =
          await scope.services.notifications.updatePreference(
        eventType: item.eventType,
        channel: channel,
        enabled: enabled,
      );

      if (!mounted) {
        return;
      }

      setState(() {
        _preferences = updated;
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _updatingKey = null;
        });
      }
    }
  }

  Widget _feedTab(BuildContext context, AppLocalizations l10n) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String locale = StudyHubScope.of(context).settings.localeCode;

    if (_notifications.isEmpty) {
      return Center(child: Text(l10n.notificationsEmpty));
    }

    return ListView.separated(
      padding: const EdgeInsets.all(16),
      itemCount: _notifications.length,
      separatorBuilder: (BuildContext context, int index) =>
          const SizedBox(height: 10),
      itemBuilder: (BuildContext context, int index) {
        final generated.NotificationResponse item = _notifications[index];

        return Card(
          elevation: 0,
          color: colors.surfaceContainerLow,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  item.title,
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 4),
                Text(item.body),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: [
                    ...item.channels.map(
                      (generated.NotificationChannel channel) => Chip(
                        label: Text(
                          localizeNotificationChannel(
                              l10n, notificationChannelWire(channel)),
                        ),
                        visualDensity: VisualDensity.compact,
                      ),
                    ),
                    Text(
                      formatDateTime(item.createdAt, locale),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _preferencesTab(BuildContext context, AppLocalizations l10n) {
    if (_preferences.isEmpty) {
      return Center(child: Text(l10n.notificationsPreferencesEmpty));
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        ActionErrorBanner(error: _actionError),
        ..._preferences.map((generated.NotificationPreferenceResponse item) {
          final String channel = notificationChannelWire(item.channel);
          final String key = '${item.eventType}:$channel';
          final bool busy = _updatingKey == key;

          return Card(
            elevation: 0,
            color: Theme.of(context).colorScheme.surfaceContainerLow,
            margin: const EdgeInsets.only(bottom: 8),
            child: SwitchListTile(
              key: Key('notification-pref-$key'),
              value: item.enabled,
              onChanged: _updatingKey == null
                  ? (bool value) => _togglePreference(item, value)
                  : null,
              title: Text(item.eventType),
              subtitle: Text(localizeNotificationChannel(l10n, channel)),
              secondary: busy
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(strokeWidth: 2))
                  : null,
            ),
          );
        }),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          title: Text(l10n.notificationsTitle),
          actions: [
            SettingsActionButton(settings: scope.settings),
            IconButton(
              key: const Key('notifications-refresh'),
              onPressed: _loading ? null : _load,
              icon: const Icon(Icons.refresh),
              tooltip: l10n.commonRefresh,
            ),
          ],
          bottom: TabBar(
            tabs: [
              Tab(text: l10n.notificationsTabFeed),
              Tab(text: l10n.notificationsTabPreferences),
            ],
          ),
        ),
        body: SafeArea(
          child: _loading
              ? const Center(child: CircularProgressIndicator())
              : _error != null
                  ? Padding(
                      padding: const EdgeInsets.all(16),
                      child: SingleChildScrollView(
                        child:
                            AsyncContent<List<generated.NotificationResponse>>(
                          loading: false,
                          error: _error,
                          value: const <generated.NotificationResponse>[],
                          onRetry: _load,
                          builder: (BuildContext context,
                                  List<generated.NotificationResponse> value) =>
                              const SizedBox.shrink(),
                        ),
                      ),
                    )
                  : TabBarView(
                      children: [
                        _feedTab(context, l10n),
                        _preferencesTab(context, l10n),
                      ],
                    ),
        ),
      ),
    );
  }
}
