/// Нижняя панель с деталями занятия, онлайн-ссылкой и посещаемостью.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../core/api/app_services.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/link_launcher.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';

/// Панель деталей занятия для студента, родителя и преподавателя.
class LessonDetailSheet extends StatefulWidget {
  /// Создаёт панель деталей занятия.
  const LessonDetailSheet({
    super.key,
    required this.event,
    required this.services,
    required this.localeCode,
  });

  /// Событие календаря (занятие).
  final generated.CalendarEventResponse event;

  /// Репозитории данных приложения.
  final AppServices services;

  /// Код языка форматирования дат.
  final String localeCode;

  @override
  State<LessonDetailSheet> createState() => _LessonDetailSheetState();
}

class _LessonDetailSheetState extends State<LessonDetailSheet> {
  List<generated.AttendanceResponse>? _attendance;
  bool _loading = true;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _loadAttendance();
  }

  Future<void> _loadAttendance() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.AttendanceResponse> records =
          await widget.services.attendance.getLessonAttendance(widget.event.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _attendance = records;
        _loading = false;
      });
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

  Future<void> _openLink() async {
    final String? url = widget.event.meetingUrl;

    if (url == null || url.isEmpty) {
      return;
    }

    final bool opened = await openExternalUrl(url);

    if (!opened && mounted) {
      Navigator.of(context).pop(false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final generated.CalendarEventResponse event = widget.event;
    final ColorScheme colors = Theme.of(context).colorScheme;

    return SafeArea(
      child: ConstrainedBox(
        constraints: BoxConstraints(
          maxHeight: MediaQuery.of(context).size.height * 0.8,
        ),
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                l10n.scheduleLessonDetails,
                style: Theme.of(context)
                    .textTheme
                    .titleLarge
                    ?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 12),
              Text(
                '${event.courseTitle} — ${event.groupTitle}',
                style: Theme.of(context).textTheme.titleMedium,
              ),
              const SizedBox(height: 8),
              Text(event.topicTitle,
                  style: Theme.of(context).textTheme.bodyLarge),
              const SizedBox(height: 8),
              Text(
                '${formatDateTime(event.startsAt, widget.localeCode)} — '
                '${formatTime(event.endsAt, widget.localeCode)}',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              const SizedBox(height: 4),
              Text(
                '${event.branchName} · ${localizeLessonFormat(l10n, event.format)}'
                '${event.location != null && event.location!.isNotEmpty ? ' · ${event.location}' : ''}',
                style: Theme.of(context)
                    .textTheme
                    .bodySmall
                    ?.copyWith(color: colors.onSurfaceVariant),
              ),
              const SizedBox(height: 8),
              Align(
                alignment: Alignment.centerLeft,
                child: Chip(
                  label: Text(localizeLessonStatus(
                      l10n, lessonStatusWire(event.status))),
                ),
              ),
              if (event.cancellationReason != null &&
                  event.cancellationReason!.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text(
                  l10n.scheduleCancelledReason(event.cancellationReason!),
                  style: TextStyle(color: colors.error),
                ),
              ],
              if (event.meetingUrl != null && event.meetingUrl!.isNotEmpty) ...[
                const SizedBox(height: 12),
                FilledButton.icon(
                  key: const Key('lesson-detail-meeting-link'),
                  onPressed: _openLink,
                  icon: const Icon(Icons.video_call_outlined),
                  label: Text(l10n.scheduleOpenMeeting),
                ),
              ],
              const SizedBox(height: 16),
              Text(
                l10n.scheduleAttendance,
                style: Theme.of(context)
                    .textTheme
                    .titleMedium
                    ?.copyWith(fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 8),
              if (_loading)
                const Center(
                    child: Padding(
                        padding: EdgeInsets.all(12),
                        child: CircularProgressIndicator()))
              else if (_error != null)
                Text(l10n.errorNetwork, style: TextStyle(color: colors.error))
              else if (_attendance == null || _attendance!.isEmpty)
                Text(
                  l10n.scheduleAttendanceEmpty,
                  style: Theme.of(context)
                      .textTheme
                      .bodyMedium
                      ?.copyWith(color: colors.onSurfaceVariant),
                )
              else
                ..._attendance!.map(
                  (generated.AttendanceResponse record) => ListTile(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.fact_check_outlined),
                    title: Text(
                      localizeAttendanceStatus(
                          l10n, attendanceStatusWire(record.status)),
                    ),
                    subtitle:
                        record.comment != null && record.comment!.isNotEmpty
                            ? Text(record.comment!)
                            : null,
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
