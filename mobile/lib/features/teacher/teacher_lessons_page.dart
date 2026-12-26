/// Экран преподавателя: занятия группы, отметки, проведение и онлайн-ссылки.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/api_error.dart';
import '../../core/api/app_models.dart';
import '../../core/api/date_utils.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/link_launcher.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';
import 'teacher_attendance_sheet.dart';

/// Показывает занятия группы и позволяет проводить их и отмечать посещаемость.
class TeacherLessonsPage extends StatefulWidget {
  /// Создаёт экран занятий преподавателя.
  const TeacherLessonsPage({
    super.key,
    this.initialLessonId,
  });

  /// UUID занятия для подсветки и выбора группы (из push-перехода).
  final String? initialLessonId;

  @override
  State<TeacherLessonsPage> createState() => _TeacherLessonsPageState();
}

class _TeacherLessonsPageState extends State<TeacherLessonsPage> {
  bool _started = false;
  bool _loadingGroups = true;
  bool _loadingData = false;
  Object? _error;
  Object? _actionError;
  String? _success;
  List<generated.GroupResponse> _groups = <generated.GroupResponse>[];
  String? _selectedGroupId;
  List<generated.LessonResponse> _lessons = <generated.LessonResponse>[];
  List<generated.GroupStudentResponse> _students =
      <generated.GroupStudentResponse>[];
  String? _busyLessonId;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _initialize();
    }
  }

  Future<void> _initialize() async {
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _loadingGroups = true;
      _error = null;
    });

    try {
      final List<generated.GroupResponse> groups =
          await scope.services.groups.getGroups();

      if (!mounted) {
        return;
      }

      String? groupId;

      if (groups.isNotEmpty) {
        groupId = groups.first.id;

        if (widget.initialLessonId != null) {
          groupId =
              await _findGroupForLesson(groups, widget.initialLessonId!) ??
                  groupId;
        }
      }

      setState(() {
        _groups = groups;
        _selectedGroupId = groupId;
        _loadingGroups = false;
      });

      if (groupId != null) {
        await _loadGroup(groupId);
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loadingGroups = false;
        });
      }
    }
  }

  Future<String?> _findGroupForLesson(
      List<generated.GroupResponse> groups, String lessonId) async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final DateTime now = DateTime.now();

    try {
      final CachedResult<List<generated.CalendarEventResponse>> calendar =
          await scope.services.schedule.getCalendar(
        cacheScope: scope.session.user?.id ?? 'anonymous',
        from: toApiDate(now.subtract(const Duration(days: 60))),
        to: toApiDate(now.add(const Duration(days: 120))),
      );

      for (final generated.CalendarEventResponse event in calendar.data) {
        if (event.id == lessonId) {
          return event.groupId;
        }
      }
    } catch (_) {
      // Если календарь недоступен, остаёмся на первой группе.
    }

    return null;
  }

  Future<void> _loadGroup(String groupId) async {
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _loadingData = true;
      _error = null;
      _actionError = null;
    });

    try {
      final List<generated.LessonResponse> lessons =
          await scope.services.schedule.getGroupLessons(groupId);
      final List<generated.GroupStudentResponse> students =
          await scope.services.groups.getGroupStudents(groupId);

      if (!mounted) {
        return;
      }

      final List<generated.LessonResponse> sorted =
          List<generated.LessonResponse>.of(lessons)
            ..sort((generated.LessonResponse a, generated.LessonResponse b) =>
                a.startsAt.compareTo(b.startsAt));

      if (widget.initialLessonId != null) {
        sorted.sort((generated.LessonResponse a, generated.LessonResponse b) {
          if (a.id == widget.initialLessonId) {
            return -1;
          }

          if (b.id == widget.initialLessonId) {
            return 1;
          }

          return a.startsAt.compareTo(b.startsAt);
        });
      }

      setState(() {
        _lessons = sorted;
        _students = students;
        _loadingData = false;
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loadingData = false;
        });
      }
    }
  }

  Future<void> _selectGroup(String? groupId) async {
    if (groupId == null || groupId == _selectedGroupId || _loadingData) {
      return;
    }

    setState(() {
      _selectedGroupId = groupId;
      _success = null;
    });
    await _loadGroup(groupId);
  }

  Future<void> _markHeld(generated.LessonResponse lesson) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _busyLessonId = lesson.id;
      _actionError = null;
      _success = null;
    });

    try {
      await scope.services.schedule.markLessonHeld(lesson.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _success = l10n.teacherHeldSuccess;
      });
      await _loadGroup(_selectedGroupId!);
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _busyLessonId = null;
        });
      }
    }
  }

  Future<void> _publishLink(generated.LessonResponse lesson, String url) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String trimmed = url.trim();

    if (trimmed.isEmpty) {
      setState(() {
        _actionError = const ApiException(code: 'validation_error');
        _success = null;
      });
      return;
    }

    setState(() {
      _busyLessonId = lesson.id;
      _actionError = null;
      _success = null;
    });

    try {
      await scope.services.schedule
          .publishMeetingLink(lessonId: lesson.id, meetingUrl: trimmed);

      if (!mounted) {
        return;
      }

      setState(() {
        _success = l10n.teacherLinkPublished;
      });
      await _loadGroup(_selectedGroupId!);
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _busyLessonId = null;
        });
      }
    }
  }

  Future<void> _openAttendance(generated.LessonResponse lesson) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final bool? saved = await showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (BuildContext sheetContext) => TeacherAttendanceSheet(
        lesson: lesson,
        students: _students,
        services: scope.services,
        localeCode: scope.settings.localeCode,
      ),
    );

    if (saved == true && mounted) {
      setState(() {
        _success = l10n.teacherAttendanceSaved;
      });
    }
  }

  Future<void> _openMeetingLink(generated.LessonResponse lesson) async {
    final String? url = lesson.meetingUrl;

    if (url == null || url.isEmpty) {
      return;
    }

    final bool opened = await openExternalUrl(url);

    if (!opened && mounted) {
      setState(() {
        _actionError = const ApiException(code: 'invalid_url');
      });
    }
  }

  Widget _lessonCard(BuildContext context, AppLocalizations l10n,
      generated.LessonResponse lesson) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String locale = StudyHubScope.of(context).settings.localeCode;
    final String status = lessonStatusWire(lesson.status);
    final bool highlighted = widget.initialLessonId == lesson.id;
    final bool busy = _busyLessonId == lesson.id;

    return Card(
      key: Key('teacher-lesson-${lesson.id}'),
      elevation: 0,
      color: highlighted
          ? colors.primaryContainer.withValues(alpha: 0.35)
          : colors.surfaceContainerLow,
      margin: const EdgeInsets.only(bottom: 10),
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
                    lesson.planItemTitle,
                    style: Theme.of(context)
                        .textTheme
                        .titleMedium
                        ?.copyWith(fontWeight: FontWeight.w700),
                  ),
                ),
                const SizedBox(width: 8),
                Chip(label: Text(localizeLessonStatus(l10n, status))),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              '${formatDateTime(lesson.startsAt, locale)} — ${formatTime(lesson.endsAt, locale)}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 2),
            Text(
              '${localizeLessonFormat(l10n, lesson.format)}'
              '${lesson.location != null && lesson.location!.isNotEmpty ? ' · ${lesson.location}' : ''}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            if (lesson.meetingUrl != null && lesson.meetingUrl!.isNotEmpty) ...[
              const SizedBox(height: 8),
              OutlinedButton.icon(
                onPressed: () => _openMeetingLink(lesson),
                icon: const Icon(Icons.video_call_outlined, size: 18),
                label: Text(l10n.scheduleOpenMeeting),
              ),
            ],
            const SizedBox(height: 10),
            _MeetingLinkEditor(
              key: ValueKey<String>(
                  'meeting-link-${lesson.id}-${lesson.meetingUrl ?? ''}'),
              lesson: lesson,
              enabled: !busy,
              l10n: l10n,
              onPublish: (String url) => _publishLink(lesson, url),
            ),
            const SizedBox(height: 10),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                if (status == 'planned')
                  FilledButton.icon(
                    key: Key('teacher-mark-held-${lesson.id}'),
                    onPressed: busy ? null : () => _markHeld(lesson),
                    icon: busy
                        ? const SizedBox(
                            width: 16,
                            height: 16,
                            child: CircularProgressIndicator(strokeWidth: 2))
                        : const Icon(Icons.check_circle_outline),
                    label: Text(l10n.teacherMarkHeld),
                  ),
                OutlinedButton.icon(
                  key: Key('teacher-attendance-${lesson.id}'),
                  onPressed: _busyLessonId == null
                      ? () => _openAttendance(lesson)
                      : null,
                  icon: const Icon(Icons.fact_check_outlined),
                  label: Text(l10n.teacherAttendance),
                ),
              ],
            ),
          ],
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
        title: Text(l10n.teacherLessonsTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
          IconButton(
            key: const Key('teacher-lessons-refresh'),
            onPressed: _loadingData || _selectedGroupId == null
                ? null
                : () => _loadGroup(_selectedGroupId!),
            icon: const Icon(Icons.refresh),
            tooltip: l10n.commonRefresh,
          ),
        ],
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            if (_loadingGroups)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 40),
                child: Center(child: CircularProgressIndicator()),
              )
            else if (_error != null && _groups.isEmpty)
              AsyncContent<List<generated.GroupResponse>>(
                loading: false,
                error: _error,
                value: const <generated.GroupResponse>[],
                onRetry: _initialize,
                builder: (BuildContext context,
                        List<generated.GroupResponse> value) =>
                    const SizedBox.shrink(),
              )
            else if (_groups.isEmpty)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 32),
                child: Text(l10n.teacherNoGroups, textAlign: TextAlign.center),
              )
            else ...[
              Card(
                elevation: 0,
                color: Theme.of(context).colorScheme.surfaceContainerLow,
                child: Padding(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  child: Row(
                    children: [
                      Text('${l10n.teacherGroup}: '),
                      const SizedBox(width: 8),
                      Expanded(
                        child: DropdownButton<String>(
                          key: const Key('teacher-group-selector'),
                          value: _selectedGroupId,
                          isExpanded: true,
                          underline: const SizedBox.shrink(),
                          items: _groups
                              .map(
                                (generated.GroupResponse group) =>
                                    DropdownMenuItem<String>(
                                  value: group.id,
                                  child: Text(group.title,
                                      overflow: TextOverflow.ellipsis),
                                ),
                              )
                              .toList(),
                          onChanged: _loadingData ? null : _selectGroup,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),
              ActionErrorBanner(error: _actionError),
              if (_success != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: InlineMessage(
                    key: const Key('teacher-success'),
                    message: _success!,
                    isError: false,
                  ),
                ),
              if (_loadingData)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 32),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (_error != null)
                AsyncContent<List<generated.LessonResponse>>(
                  loading: false,
                  error: _error,
                  value: const <generated.LessonResponse>[],
                  onRetry: () => _loadGroup(_selectedGroupId!),
                  builder: (BuildContext context,
                          List<generated.LessonResponse> value) =>
                      const SizedBox.shrink(),
                )
              else if (_lessons.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 32),
                  child:
                      Text(l10n.teacherNoLessons, textAlign: TextAlign.center),
                )
              else
                ..._lessons.map((generated.LessonResponse lesson) =>
                    _lessonCard(context, l10n, lesson)),
            ],
          ],
        ),
      ),
    );
  }
}

class _MeetingLinkEditor extends StatefulWidget {
  const _MeetingLinkEditor({
    super.key,
    required this.lesson,
    required this.enabled,
    required this.l10n,
    required this.onPublish,
  });

  final generated.LessonResponse lesson;
  final bool enabled;
  final AppLocalizations l10n;
  final Future<void> Function(String url) onPublish;

  @override
  State<_MeetingLinkEditor> createState() => _MeetingLinkEditorState();
}

class _MeetingLinkEditorState extends State<_MeetingLinkEditor> {
  late final TextEditingController _controller;

  @override
  void initState() {
    super.initState();
    _controller = TextEditingController(text: widget.lesson.meetingUrl ?? '');
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        TextField(
          controller: _controller,
          enabled: widget.enabled,
          keyboardType: TextInputType.url,
          decoration: InputDecoration(
            labelText: widget.l10n.teacherMeetingLink,
            hintText: widget.l10n.teacherMeetingLinkHint,
            border: const OutlineInputBorder(),
          ),
        ),
        const SizedBox(height: 6),
        Align(
          alignment: Alignment.centerLeft,
          child: OutlinedButton(
            onPressed: widget.enabled
                ? () => widget.onPublish(_controller.text)
                : null,
            child: Text(widget.l10n.teacherPublishLink),
          ),
        ),
      ],
    );
  }
}
