/// Панель выставления отметок посещаемости занятия преподавателем.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../core/api/api_error.dart';
import '../../core/api/app_services.dart';
import '../../core/api/attendance_repository.dart';
import '../../core/device/device_id.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';

/// Массовая отметка посещаемости активных студентов группы.
class TeacherAttendanceSheet extends StatefulWidget {
  /// Создаёт панель отметок посещаемости.
  const TeacherAttendanceSheet({
    super.key,
    required this.lesson,
    required this.students,
    required this.services,
    required this.localeCode,
  });

  /// Занятие, для которого выставляются отметки.
  final generated.LessonResponse lesson;

  /// Записи студентов группы (будут отфильтрованы по статусу `active`).
  final List<generated.GroupStudentResponse> students;

  /// Репозитории данных приложения.
  final AppServices services;

  /// Код языка форматирования дат.
  final String localeCode;

  @override
  State<TeacherAttendanceSheet> createState() => _TeacherAttendanceSheetState();
}

class _TeacherAttendanceSheetState extends State<TeacherAttendanceSheet> {
  final TextEditingController _reasonController = TextEditingController();
  final Map<String, String> _marks = <String, String>{};
  bool _loading = true;
  bool _saving = false;
  Object? _error;

  static const List<String> _statuses = <String>[
    'present',
    'late',
    'absent',
    'excused',
    'makeup_attended',
  ];

  List<generated.GroupStudentResponse> get _activeStudents {
    return widget.students
        .where((generated.GroupStudentResponse item) =>
            item.status == generated.GroupStudentStatus.active)
        .toList();
  }

  @override
  void initState() {
    super.initState();
    _loadAttendance();
  }

  @override
  void dispose() {
    _reasonController.dispose();
    super.dispose();
  }

  Future<void> _loadAttendance() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.AttendanceResponse> records = await widget
          .services.attendance
          .getLessonAttendance(widget.lesson.id);

      if (!mounted) {
        return;
      }

      setState(() {
        for (final generated.GroupStudentResponse student in _activeStudents) {
          _marks[student.studentId] = 'present';
        }

        for (final generated.AttendanceResponse record in records) {
          _marks[record.studentId] = attendanceStatusWire(record.status);
        }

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

  Future<void> _save() async {
    final List<generated.GroupStudentResponse> activeStudents = _activeStudents;
    final List<AttendanceMarkDraft> drafts = activeStudents
        .map(
          (generated.GroupStudentResponse student) => AttendanceMarkDraft(
            studentId: student.studentId,
            status: _marks[student.studentId] ?? 'present',
          ),
        )
        .toList();
    final String reason = _reasonController.text.trim();

    setState(() {
      _saving = true;
      _error = null;
    });

    try {
      await widget.services.attendance.saveLessonAttendance(
        lessonId: widget.lesson.id,
        marks: drafts,
        idempotencyKey: generateDeviceId(),
        reason: reason.isEmpty ? null : reason,
      );

      if (!mounted) {
        return;
      }

      Navigator.of(context).pop(true);
    } on ApiException catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _saving = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _error = const ApiException(code: 'unknown_error');
          _saving = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final List<generated.GroupStudentResponse> activeStudents = _activeStudents;

    return SafeArea(
      child: ConstrainedBox(
        constraints: BoxConstraints(
            maxHeight: MediaQuery.of(context).size.height * 0.85),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                l10n.teacherAttendance,
                style: Theme.of(context)
                    .textTheme
                    .titleLarge
                    ?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 4),
              Text(
                '${widget.lesson.planItemTitle} · ${formatDateTime(widget.lesson.startsAt, widget.localeCode)}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 12),
              ActionErrorBanner(error: _error),
              Expanded(
                child: _loading
                    ? const Center(child: CircularProgressIndicator())
                    : _error != null && activeStudents.isEmpty
                        ? const SizedBox.shrink()
                        : activeStudents.isEmpty
                            ? Center(child: Text(l10n.teacherNoStudents))
                            : ListView(
                                children: [
                                  ...activeStudents.map(
                                    (generated.GroupStudentResponse student) =>
                                        Padding(
                                      padding:
                                          const EdgeInsets.only(bottom: 10),
                                      child: Row(
                                        children: [
                                          Expanded(
                                            child: Text(
                                              student.studentId.length > 8
                                                  ? student.studentId
                                                      .substring(0, 8)
                                                  : student.studentId,
                                              style: const TextStyle(
                                                  fontWeight: FontWeight.w600),
                                            ),
                                          ),
                                          DropdownButton<String>(
                                            key: Key(
                                                'attendance-mark-${student.studentId}'),
                                            value: _marks[student.studentId] ??
                                                'present',
                                            items: _statuses
                                                .map(
                                                  (String status) =>
                                                      DropdownMenuItem<String>(
                                                    value: status,
                                                    child: Text(
                                                        localizeAttendanceStatus(
                                                            l10n, status)),
                                                  ),
                                                )
                                                .toList(),
                                            onChanged: _saving
                                                ? null
                                                : (String? value) {
                                                    if (value != null) {
                                                      setState(() {
                                                        _marks[student
                                                            .studentId] = value;
                                                      });
                                                    }
                                                  },
                                          ),
                                        ],
                                      ),
                                    ),
                                  ),
                                  const SizedBox(height: 8),
                                  TextField(
                                    key: const Key('attendance-reason'),
                                    controller: _reasonController,
                                    decoration: InputDecoration(
                                      labelText: l10n.teacherReason,
                                      hintText: l10n.teacherReasonHint,
                                      border: const OutlineInputBorder(),
                                    ),
                                  ),
                                  const SizedBox(height: 12),
                                  FilledButton.icon(
                                    key: const Key('attendance-save'),
                                    onPressed: _saving ? null : _save,
                                    icon: _saving
                                        ? const SizedBox(
                                            width: 16,
                                            height: 16,
                                            child: CircularProgressIndicator(
                                                strokeWidth: 2),
                                          )
                                        : const Icon(Icons.save_outlined),
                                    label: Text(l10n.teacherSaveAttendance),
                                  ),
                                ],
                              ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
