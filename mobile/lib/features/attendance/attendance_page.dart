/// Экран посещаемости, оценок и отработок студента или подопечного.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/api_error.dart';
import '../../core/api/app_models.dart';
import '../../core/api/date_utils.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';

/// Экран посещаемости с агрегатами успеваемости и записью на отработки.
class AttendancePage extends StatefulWidget {
  /// Создаёт экран посещаемости.
  const AttendancePage({super.key});

  @override
  State<AttendancePage> createState() => _AttendancePageState();
}

class _AttendancePageState extends State<AttendancePage> {
  late DateTime _fromDate;
  late DateTime _toDate;
  bool _started = false;
  bool _loading = true;
  bool _fromCache = false;
  Object? _error;
  List<generated.GuardianLinkResponse> _activeWards =
      <generated.GuardianLinkResponse>[];
  String? _selectedStudentId;
  CachedResult<generated.StudentAnalyticsResponse>? _analytics;
  List<generated.MakeupResponse> _makeups = <generated.MakeupResponse>[];
  List<generated.CalendarEventResponse> _pastLessons =
      <generated.CalendarEventResponse>[];
  String? _selectedLessonId;
  String? _missedAttendanceId;
  List<generated.MakeupAvailableSlotResponse>? _slots;
  Object? _slotError;
  String? _slotMessage;
  String? _bookingSlotId;
  String? _cancellingBookingId;
  Object? _actionError;
  String? _successMessage;

  @override
  void initState() {
    super.initState();
    final DateTime now = DateTime.now();
    _toDate = now;
    _fromDate = now.subtract(const Duration(days: 90));
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _initialize();
    }
  }

  String get _role => StudyHubScope.of(context).session.user?.role ?? '';

  Future<void> _initialize() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final AppUser? user = scope.session.user;

    if (user == null) {
      setState(() {
        _loading = false;
      });
      return;
    }

    if (_role != 'parent') {
      _selectedStudentId = user.id;
      await _loadStudentData();
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.GuardianLinkResponse> links =
          await scope.services.guardians.getLinks();

      if (!mounted) {
        return;
      }

      final List<generated.GuardianLinkResponse> active = links
          .where((generated.GuardianLinkResponse link) =>
              guardianLinkStatusWire(link.status) == 'active')
          .toList();
      setState(() {
        _activeWards = active;
        _selectedStudentId = active.isEmpty ? null : active.first.studentId;
      });

      if (active.isEmpty) {
        setState(() {
          _loading = false;
        });
        return;
      }

      await _loadStudentData();
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loading = false;
        });
      }
    }
  }

  Future<void> _loadStudentData() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String? studentId = _selectedStudentId;

    if (studentId == null) {
      return;
    }

    setState(() {
      _loading = true;
      _error = null;
      _actionError = null;
      _successMessage = null;
      _resetSlotSelection();
    });

    try {
      final CachedResult<generated.StudentAnalyticsResponse> analytics =
          await scope.services.analytics.getStudentAnalytics(
        studentId: studentId,
        from: toApiDate(_fromDate),
        to: toApiDate(_toDate),
      );
      List<generated.MakeupResponse> makeups = <generated.MakeupResponse>[];
      bool offline = analytics.fromCache;

      try {
        makeups = await scope.services.attendance.getMakeups();
      } on ApiException catch (error) {
        if (!error.isTransportError) {
          rethrow;
        }

        offline = true;
      }

      List<generated.CalendarEventResponse> pastLessons =
          <generated.CalendarEventResponse>[];

      try {
        final CachedResult<List<generated.CalendarEventResponse>> calendar =
            await scope.services.schedule.getCalendar(
          cacheScope: scope.session.user?.id ?? 'anonymous',
          from: toApiDate(DateTime.now().subtract(const Duration(days: 365))),
          to: toApiDate(DateTime.now()),
        );
        pastLessons = calendar.data
            .where(
              (generated.CalendarEventResponse event) =>
                  lessonStatusWire(event.status) == 'held',
            )
            .toList()
          ..sort(
            (generated.CalendarEventResponse a,
                    generated.CalendarEventResponse b) =>
                b.startsAt.compareTo(a.startsAt),
          );
      } on ApiException catch (error) {
        if (!error.isTransportError) {
          rethrow;
        }

        offline = true;
      }

      if (!mounted) {
        return;
      }

      setState(() {
        _analytics = analytics;
        _makeups = makeups;
        _pastLessons = pastLessons;
        _fromCache = offline;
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

  void _resetSlotSelection() {
    _selectedLessonId = null;
    _missedAttendanceId = null;
    _slots = null;
    _slotError = null;
    _slotMessage = null;
  }

  Future<void> _selectWard(String? studentId) async {
    if (studentId == null || studentId == _selectedStudentId) {
      return;
    }

    setState(() {
      _selectedStudentId = studentId;
    });
    await _loadStudentData();
  }

  Future<void> _findSlots() async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String? lessonId = _selectedLessonId;
    final String? studentId = _selectedStudentId;

    if (lessonId == null || studentId == null) {
      return;
    }

    setState(() {
      _slotError = null;
      _slotMessage = null;
      _slots = null;
      _missedAttendanceId = null;
    });

    try {
      final List<generated.AttendanceResponse> records =
          await scope.services.attendance.getLessonAttendance(lessonId);
      final generated.AttendanceResponse? missed =
          _findMissedRecord(records, studentId);

      if (missed == null) {
        setState(() {
          _slotMessage = l10n.attendanceNoMissedAttendance;
        });
        return;
      }

      final List<generated.MakeupAvailableSlotResponse> slots =
          await scope.services.attendance.getAvailableSlots(missed.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _missedAttendanceId = missed.id;
        _slots = slots;
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _slotError = error;
        });
      }
    }
  }

  generated.AttendanceResponse? _findMissedRecord(
    List<generated.AttendanceResponse> records,
    String studentId,
  ) {
    for (final generated.AttendanceResponse record in records) {
      if (record.studentId != studentId) {
        continue;
      }

      final String status = attendanceStatusWire(record.status);

      if (status == 'absent' || status == 'excused') {
        return record;
      }
    }

    return null;
  }

  Future<void> _bookSlot(generated.MakeupAvailableSlotResponse slot) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String? attendanceId = _missedAttendanceId;

    if (attendanceId == null) {
      return;
    }

    setState(() {
      _bookingSlotId = slot.id;
      _slotError = null;
      _actionError = null;
      _successMessage = null;
    });

    try {
      await scope.services.attendance.createMakeup(
        attendanceId: attendanceId,
        targetLessonId: slot.id,
      );
      final List<generated.MakeupResponse> makeups =
          await scope.services.attendance.getMakeups();

      if (!mounted) {
        return;
      }

      setState(() {
        _makeups = makeups;
        _successMessage = l10n.attendanceMakeupBookedSuccess;
        _resetSlotSelection();
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _slotError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _bookingSlotId = null;
        });
      }
    }
  }

  Future<void> _cancelMakeup(generated.MakeupResponse booking) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _cancellingBookingId = booking.id;
      _actionError = null;
      _successMessage = null;
    });

    try {
      await scope.services.attendance.cancelMakeup(booking.id);
      final List<generated.MakeupResponse> makeups =
          await scope.services.attendance.getMakeups();

      if (!mounted) {
        return;
      }

      setState(() {
        _makeups = makeups;
        _successMessage = l10n.attendanceMakeupCancelledSuccess;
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
          _cancellingBookingId = null;
        });
      }
    }
  }

  Future<void> _pickPeriodDate({required bool isFrom}) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: isFrom ? _fromDate : _toDate,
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
    await _loadStudentData();
  }

  Widget _buildSummary(BuildContext context, AppLocalizations l10n,
      generated.StudentAnalyticsResponse report) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final generated.AttendanceStats attendance = report.attendance;
    final generated.SubmissionStats submissions = report.submissions;
    final generated.QuizStats quizzes = report.quizzes;
    final String averageScore = submissions.averageScorePercent == null
        ? '—'
        : formatAverage(submissions.averageScorePercent,
            StudyHubScope.of(context).settings.localeCode);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Card(
          elevation: 0,
          color: colors.surfaceContainerLow,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  l10n.attendanceSummary,
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                Text(l10n.attendanceTotal('${attendance.totalMarks}')),
                if (attendance.attendanceRatePercent != null)
                  Text(l10n
                      .attendanceRate('${attendance.attendanceRatePercent}')),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    Chip(
                        label: Text(
                            '${l10n.attendancePresent}: ${attendance.present}')),
                    Chip(
                        label: Text(
                            '${l10n.attendanceAbsent}: ${attendance.absent}')),
                    Chip(
                        label: Text(
                            '${l10n.attendanceExcused}: ${attendance.excused}')),
                    Chip(
                        label: Text(
                            '${l10n.attendanceMakeupAttended}: ${attendance.makeupAttended}')),
                  ],
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 10),
        Card(
          elevation: 0,
          color: colors.surfaceContainerLow,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  l10n.attendanceGradesTitle,
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                Text(
                  l10n.attendanceSubmissions(
                    '${submissions.submissionsTotal}',
                    '${submissions.gradedTotal}',
                    '${submissions.lateTotal}',
                  ),
                ),
                const SizedBox(height: 4),
                Text(l10n.attendanceAverageScore(averageScore)),
                const SizedBox(height: 4),
                Text(
                  l10n.attendanceQuizzes(
                      '${quizzes.attemptsTotal}', '${quizzes.passedTotal}'),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _makeupCard(BuildContext context, AppLocalizations l10n,
      generated.MakeupResponse booking) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String status = makeupStatusWire(booking.status);
    final bool canCancel = status == 'booked';

    return Card(
      elevation: 0,
      color: colors.surfaceContainerLow,
      margin: const EdgeInsets.only(bottom: 8),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    l10n.attendanceMakeupLesson(booking.missedTopicTitle),
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                ),
                Chip(label: Text(localizeMakeupStatus(l10n, status))),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              l10n.attendanceMakeupTarget(
                formatDateTime(booking.targetStartsAt,
                    StudyHubScope.of(context).settings.localeCode),
                booking.targetGroupTitle,
              ),
            ),
            if (canCancel) ...[
              const SizedBox(height: 8),
              OutlinedButton(
                key: Key('makeup-cancel-${booking.id}'),
                onPressed: _cancellingBookingId == null
                    ? () => _cancelMakeup(booking)
                    : null,
                child: _cancellingBookingId == booking.id
                    ? const SizedBox(
                        width: 16,
                        height: 16,
                        child: CircularProgressIndicator(strokeWidth: 2))
                    : Text(l10n.attendanceCancelMakeup),
              ),
            ],
          ],
        ),
      ),
    );
  }

  Widget _bookingSection(BuildContext context, AppLocalizations l10n) {
    if (_role == 'teacher') {
      return const SizedBox.shrink();
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Card(
          elevation: 0,
          color: Theme.of(context).colorScheme.surfaceContainerLow,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  l10n.attendanceBookNewTitle,
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 10),
                if (_pastLessons.isEmpty)
                  Text(l10n.attendanceNoMissedLessons)
                else ...[
                  DropdownButton<String>(
                    key: const Key('attendance-lesson-selector'),
                    value: _selectedLessonId,
                    isExpanded: true,
                    hint: Text(l10n.attendanceSelectMissedLesson),
                    items: _pastLessons
                        .map(
                          (generated.CalendarEventResponse event) =>
                              DropdownMenuItem<String>(
                            value: event.id,
                            child: Text(
                              '${formatDateTime(event.startsAt, StudyHubScope.of(context).settings.localeCode)} — ${event.topicTitle}',
                              overflow: TextOverflow.ellipsis,
                            ),
                          ),
                        )
                        .toList(),
                    onChanged: (String? value) {
                      setState(() {
                        _selectedLessonId = value;
                        _missedAttendanceId = null;
                        _slots = null;
                        _slotError = null;
                        _slotMessage = null;
                      });
                    },
                  ),
                  const SizedBox(height: 8),
                  FilledButton.tonalIcon(
                    key: const Key('attendance-find-slots'),
                    onPressed: _selectedLessonId == null ? null : _findSlots,
                    icon: const Icon(Icons.search),
                    label: Text(l10n.attendanceFindSlots),
                  ),
                ],
                if (_slotError != null) ...[
                  const SizedBox(height: 10),
                  ActionErrorBanner(error: _slotError),
                ],
                if (_slotMessage != null) ...[
                  const SizedBox(height: 10),
                  Text(_slotMessage!,
                      style: const TextStyle(fontWeight: FontWeight.w500)),
                ],
                if (_slots != null) ...[
                  const SizedBox(height: 10),
                  if (_slots!.isEmpty)
                    Text(l10n.attendanceNoSlots)
                  else
                    ..._slots!.map(
                      (generated.MakeupAvailableSlotResponse slot) => Card(
                        elevation: 0,
                        color: Theme.of(context)
                            .colorScheme
                            .surfaceContainerHighest,
                        margin: const EdgeInsets.only(bottom: 8),
                        child: Padding(
                          padding: const EdgeInsets.all(12),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                '${slot.courseTitle} — ${slot.groupTitle}',
                                style: const TextStyle(
                                    fontWeight: FontWeight.w600),
                              ),
                              const SizedBox(height: 4),
                              Text(slot.topicTitle),
                              Text(
                                '${formatDateTime(slot.startsAt, StudyHubScope.of(context).settings.localeCode)} — '
                                '${formatTime(slot.endsAt, StudyHubScope.of(context).settings.localeCode)}',
                              ),
                              Text(
                                  '${slot.branchName} · ${localizeLessonFormat(l10n, slot.format)}'),
                              Text(l10n.attendanceSlotFreePlaces(
                                  '${slot.freePlaces}')),
                              const SizedBox(height: 8),
                              FilledButton(
                                key: Key('makeup-book-${slot.id}'),
                                onPressed: _bookingSlotId == null
                                    ? () => _bookSlot(slot)
                                    : null,
                                child: _bookingSlotId == slot.id
                                    ? const SizedBox(
                                        width: 16,
                                        height: 16,
                                        child: CircularProgressIndicator(
                                            strokeWidth: 2),
                                      )
                                    : Text(l10n.attendanceBookSlot),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                ],
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _content(BuildContext context, AppLocalizations l10n,
      generated.StudentAnalyticsResponse report) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (_role == 'parent' && _activeWards.isNotEmpty)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: DropdownButton<String>(
              key: const Key('attendance-ward-selector'),
              value: _selectedStudentId,
              isExpanded: true,
              items: _activeWards
                  .map(
                    (generated.GuardianLinkResponse link) =>
                        DropdownMenuItem<String>(
                      value: link.studentId,
                      child: Text(
                          '${l10n.attendanceWard}: ${link.studentFullName}'),
                    ),
                  )
                  .toList(),
              onChanged: _selectWard,
            ),
          ),
        Wrap(
          spacing: 8,
          runSpacing: 8,
          children: [
            OutlinedButton.icon(
              onPressed: () => _pickPeriodDate(isFrom: true),
              icon: const Icon(Icons.event_outlined),
              label: Text(
                  '${l10n.commonFrom}: ${formatDate(_fromDate, StudyHubScope.of(context).settings.localeCode)}'),
            ),
            OutlinedButton.icon(
              onPressed: () => _pickPeriodDate(isFrom: false),
              icon: const Icon(Icons.event_available_outlined),
              label: Text(
                  '${l10n.commonTo}: ${formatDate(_toDate, StudyHubScope.of(context).settings.localeCode)}'),
            ),
          ],
        ),
        const SizedBox(height: 12),
        if (_fromCache) const OfflineBanner(),
        _buildSummary(context, l10n, report),
        const SizedBox(height: 12),
        _bookingSection(context, l10n),
        const SizedBox(height: 16),
        Text(
          l10n.attendanceMakeupsTitle,
          style: Theme.of(context)
              .textTheme
              .titleMedium
              ?.copyWith(fontWeight: FontWeight.w700),
        ),
        const SizedBox(height: 8),
        if (_makeups.isEmpty)
          Text(
            l10n.attendanceNoMakeups,
            style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  color: Theme.of(context).colorScheme.onSurfaceVariant,
                ),
          )
        else
          ..._makeups.map((generated.MakeupResponse booking) =>
              _makeupCard(context, l10n, booking)),
        const SizedBox(height: 8),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final generated.StudentAnalyticsResponse? report = _analytics?.data;

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.attendanceTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
        ],
      ),
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: _loadStudentData,
          child: ListView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.all(16),
            children: [
              if (_loading)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 40),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (_error != null)
                AsyncContent<List<generated.MakeupResponse>>(
                  loading: false,
                  error: _error,
                  value: const <generated.MakeupResponse>[],
                  onRetry: _role == 'parent' ? _initialize : _loadStudentData,
                  builder: (BuildContext context,
                          List<generated.MakeupResponse> value) =>
                      const SizedBox.shrink(),
                )
              else if (_role == 'parent' && _activeWards.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 32),
                  child: Text(l10n.financeNoWards, textAlign: TextAlign.center),
                )
              else if (report != null) ...[
                ActionErrorBanner(error: _actionError),
                if (_successMessage != null)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: InlineMessage(
                      key: const Key('attendance-success'),
                      message: _successMessage!,
                      isError: false,
                    ),
                  ),
                _content(context, l10n, report),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
