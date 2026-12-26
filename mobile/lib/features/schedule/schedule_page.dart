/// Экран расписания и календаря занятий пользователя.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/app_models.dart';
import '../../core/api/date_utils.dart';
import '../../core/settings/app_settings.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/link_launcher.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';
import 'lesson_detail_sheet.dart';

/// Экран календаря с выбором периода и деталями занятия.
class SchedulePage extends StatefulWidget {
  /// Создаёт экран расписания.
  const SchedulePage({
    super.key,
    this.initialLessonId,
  });

  /// UUID занятия, которое нужно открыть после загрузки (из push-перехода).
  final String? initialLessonId;

  @override
  State<SchedulePage> createState() => _SchedulePageState();
}

class _SchedulePageState extends State<SchedulePage> {
  late DateTime _fromDate;
  late DateTime _toDate;
  List<generated.CalendarEventResponse>? _events;
  bool _loading = true;
  bool _fromCache = false;
  bool _started = false;
  bool _focusHandled = false;
  Object? _error;

  @override
  void initState() {
    super.initState();
    final DateTime now = DateTime.now();
    _fromDate = now.subtract(const Duration(days: 30));
    _toDate = now.add(const Duration(days: 60));
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _loadEvents();
    }
  }

  Future<void> _loadEvents() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final AppSettings settings = scope.settings;

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final CachedResult<List<generated.CalendarEventResponse>> result =
          await scope.services.schedule.getCalendar(
        cacheScope: scope.session.user?.id ?? 'anonymous',
        from: toApiDate(_fromDate),
        to: toApiDate(_toDate),
      );

      if (!mounted) {
        return;
      }

      final List<generated.CalendarEventResponse> sorted =
          List<generated.CalendarEventResponse>.of(result.data)
            ..sort(
              (generated.CalendarEventResponse a,
                      generated.CalendarEventResponse b) =>
                  a.startsAt.compareTo(b.startsAt),
            );
      setState(() {
        _events = sorted;
        _fromCache = result.fromCache;
        _loading = false;
      });
      _maybeOpenFocusedLesson(settings);
    } catch (error) {
      if (!mounted) {
        return;
      }

      setState(() {
        _error = error;
        _loading = false;
      });
    }
  }

  void _maybeOpenFocusedLesson(AppSettings settings) {
    if (_focusHandled || widget.initialLessonId == null || _events == null) {
      return;
    }

    _focusHandled = true;

    for (final generated.CalendarEventResponse event in _events!) {
      if (event.id == widget.initialLessonId) {
        WidgetsBinding.instance.addPostFrameCallback((_) {
          if (mounted) {
            _openLesson(event, settings);
          }
        });
        return;
      }
    }
  }

  Future<void> _openLesson(
      generated.CalendarEventResponse event, AppSettings settings) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final bool? opened = await showModalBottomSheet<bool>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      builder: (BuildContext sheetContext) {
        return LessonDetailSheet(
          event: event,
          services: scope.services,
          localeCode: settings.localeCode,
        );
      },
    );

    if (opened == false && mounted) {
      _showSnack(l10n.scheduleLinkOpenError);
    }
  }

  Future<void> _openMeetingLink(generated.CalendarEventResponse event) async {
    final String? url = event.meetingUrl;

    if (url == null || url.isEmpty) {
      return;
    }

    final bool opened = await openExternalUrl(url);

    if (!opened && mounted) {
      _showSnack(AppLocalizations.of(context).scheduleLinkOpenError);
    }
  }

  void _showSnack(String message) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  Future<void> _pickDate({required bool isFrom}) async {
    final DateTime initial = isFrom ? _fromDate : _toDate;
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: initial,
      firstDate: DateTime(2020),
      lastDate: DateTime(2100),
    );

    if (picked == null || !mounted) {
      return;
    }

    setState(() {
      if (isFrom) {
        _fromDate = picked;
      } else {
        _toDate = picked;
      }
    });
    await _loadEvents();
  }

  Widget _eventCard(
    BuildContext context,
    generated.CalendarEventResponse event,
    AppSettings settings,
  ) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String status =
        localizeLessonStatus(l10n, lessonStatusWire(event.status));
    final String format = localizeLessonFormat(l10n, event.format);

    return Card(
      key: Key('schedule-event-${event.id}'),
      elevation: 0,
      color: colors.surfaceContainerLow,
      margin: const EdgeInsets.only(bottom: 10),
      child: InkWell(
        borderRadius: BorderRadius.circular(12),
        onTap: () => _openLesson(event, settings),
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Text(
                      '${event.courseTitle} — ${event.groupTitle}',
                      style: Theme.of(context)
                          .textTheme
                          .titleMedium
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Chip(
                    label: Text(status),
                    visualDensity: VisualDensity.compact,
                  ),
                ],
              ),
              const SizedBox(height: 6),
              Text(
                event.topicTitle,
                style: Theme.of(context).textTheme.bodyLarge,
              ),
              const SizedBox(height: 6),
              Text(
                '${formatDateTime(event.startsAt, settings.localeCode)} — '
                '${formatTime(event.endsAt, settings.localeCode)}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 4),
              Text(
                '${event.branchName} · $format'
                '${event.location != null && event.location!.isNotEmpty ? ' · ${event.location}' : ''}',
                style: Theme.of(context)
                    .textTheme
                    .bodySmall
                    ?.copyWith(color: colors.onSurfaceVariant),
              ),
              if (event.isRescheduled) ...[
                const SizedBox(height: 6),
                Text(
                  l10n.scheduleRescheduled,
                  style: Theme.of(context)
                      .textTheme
                      .labelMedium
                      ?.copyWith(color: colors.primary),
                ),
              ],
              if (event.cancellationReason != null &&
                  event.cancellationReason!.isNotEmpty) ...[
                const SizedBox(height: 6),
                Text(
                  l10n.scheduleCancelledReason(event.cancellationReason!),
                  style: Theme.of(context)
                      .textTheme
                      .bodySmall
                      ?.copyWith(color: colors.error),
                ),
              ],
              if (event.meetingUrl != null && event.meetingUrl!.isNotEmpty) ...[
                const SizedBox(height: 8),
                Align(
                  alignment: Alignment.centerLeft,
                  child: OutlinedButton.icon(
                    onPressed: () => _openMeetingLink(event),
                    icon: const Icon(Icons.video_call_outlined, size: 18),
                    label: Text(l10n.scheduleOpenMeeting),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.scheduleTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
        ],
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                OutlinedButton.icon(
                  key: const Key('schedule-from'),
                  onPressed: () => _pickDate(isFrom: true),
                  icon: const Icon(Icons.event_outlined),
                  label: Text(
                      '${l10n.commonFrom}: ${formatDate(_fromDate, scope.settings.localeCode)}'),
                ),
                OutlinedButton.icon(
                  key: const Key('schedule-to'),
                  onPressed: () => _pickDate(isFrom: false),
                  icon: const Icon(Icons.event_available_outlined),
                  label: Text(
                      '${l10n.commonTo}: ${formatDate(_toDate, scope.settings.localeCode)}'),
                ),
                FilledButton.tonalIcon(
                  key: const Key('schedule-refresh'),
                  onPressed: _loading ? null : _loadEvents,
                  icon: const Icon(Icons.refresh),
                  label: Text(l10n.commonRefresh),
                ),
              ],
            ),
            const SizedBox(height: 16),
            AsyncContent<List<generated.CalendarEventResponse>>(
              loading: _loading,
              error: _error,
              value: _events,
              fromCache: _fromCache,
              onRetry: _loadEvents,
              emptyMessage: l10n.scheduleEmpty,
              isEmpty: (List<generated.CalendarEventResponse> value) =>
                  value.isEmpty,
              builder: (BuildContext context,
                  List<generated.CalendarEventResponse> events) {
                return Column(
                  children: events
                      .map((generated.CalendarEventResponse event) =>
                          _eventCard(context, event, scope.settings))
                      .toList(),
                );
              },
            ),
          ],
        ),
      ),
    );
  }
}
