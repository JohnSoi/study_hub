/// Панель проверки сдач задания преподавателем.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../core/api/api_error.dart';
import '../../core/api/app_services.dart';
import '../../core/files/file_saver.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../core/ui/model_labels.dart';
import '../../l10n/app_localizations.dart';

/// Загружает сдачи задания и позволяет скачать файл и выставить оценку.
class TeacherSubmissionsSheet extends StatefulWidget {
  /// Создаёт панель проверки сдач.
  const TeacherSubmissionsSheet({
    super.key,
    required this.assignment,
    required this.services,
    required this.localeCode,
  });

  /// Проверяемое задание.
  final generated.AssignmentResponse assignment;

  /// Репозитории данных приложения.
  final AppServices services;

  /// Код языка форматирования дат.
  final String localeCode;

  @override
  State<TeacherSubmissionsSheet> createState() =>
      _TeacherSubmissionsSheetState();
}

class _TeacherSubmissionsSheetState extends State<TeacherSubmissionsSheet> {
  bool _loading = true;
  Object? _error;
  List<generated.SubmissionResponse> _submissions =
      <generated.SubmissionResponse>[];

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final List<generated.SubmissionResponse> submissions = await widget
          .services.learning
          .getAssignmentSubmissions(widget.assignment.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _submissions = submissions;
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

  void _replaceSubmission(generated.SubmissionResponse updated) {
    setState(() {
      _submissions = _submissions
          .map(
            (generated.SubmissionResponse item) =>
                item.id == updated.id ? updated : item,
          )
          .toList();
    });
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);

    return SafeArea(
      child: ConstrainedBox(
        constraints:
            BoxConstraints(maxHeight: MediaQuery.of(context).size.height * 0.9),
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                l10n.teacherAssignmentSubmissions,
                style: Theme.of(context)
                    .textTheme
                    .titleLarge
                    ?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 4),
              Text(
                '${widget.assignment.title} · ${l10n.learningAssignmentMaxScore('${widget.assignment.maxScore}')}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 12),
              Expanded(
                child: _loading
                    ? const Center(child: CircularProgressIndicator())
                    : _error != null
                        ? SingleChildScrollView(
                            child: AsyncContent<
                                List<generated.SubmissionResponse>>(
                              loading: false,
                              error: _error,
                              value: const <generated.SubmissionResponse>[],
                              onRetry: _load,
                              builder: (
                                BuildContext context,
                                List<generated.SubmissionResponse> value,
                              ) =>
                                  const SizedBox.shrink(),
                            ),
                          )
                        : _submissions.isEmpty
                            ? Center(
                                child:
                                    Text(l10n.teacherAssignmentNoSubmissions))
                            : ListView.separated(
                                itemCount: _submissions.length,
                                separatorBuilder:
                                    (BuildContext context, int index) =>
                                        const SizedBox(height: 10),
                                itemBuilder: (BuildContext context, int index) {
                                  final generated.SubmissionResponse
                                      submission = _submissions[index];

                                  return _SubmissionCard(
                                    key: ValueKey<String>(
                                        'submission-${submission.id}'),
                                    submission: submission,
                                    assignment: widget.assignment,
                                    services: widget.services,
                                    localeCode: widget.localeCode,
                                    onUpdated: _replaceSubmission,
                                  );
                                },
                              ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _SubmissionCard extends StatefulWidget {
  const _SubmissionCard({
    super.key,
    required this.submission,
    required this.assignment,
    required this.services,
    required this.localeCode,
    required this.onUpdated,
  });

  final generated.SubmissionResponse submission;
  final generated.AssignmentResponse assignment;
  final AppServices services;
  final String localeCode;
  final ValueChanged<generated.SubmissionResponse> onUpdated;

  @override
  State<_SubmissionCard> createState() => _SubmissionCardState();
}

class _SubmissionCardState extends State<_SubmissionCard> {
  late final TextEditingController _scoreController;
  late final TextEditingController _feedbackController;
  bool _saving = false;
  bool _downloading = false;
  Object? _error;
  String? _message;

  @override
  void initState() {
    super.initState();
    _scoreController =
        TextEditingController(text: widget.submission.score?.toString() ?? '');
    _feedbackController =
        TextEditingController(text: widget.submission.feedback ?? '');
  }

  @override
  void dispose() {
    _scoreController.dispose();
    _feedbackController.dispose();
    super.dispose();
  }

  Future<void> _grade() async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final int? score = int.tryParse(_scoreController.text.trim());

    if (score == null || score < 0 || score > widget.assignment.maxScore) {
      setState(() {
        _error = const ApiException(code: 'validation_error');
        _message = null;
      });
      return;
    }

    setState(() {
      _saving = true;
      _error = null;
      _message = null;
    });

    try {
      final generated.SubmissionResponse updated =
          await widget.services.learning.gradeSubmission(
        submissionId: widget.submission.id,
        score: score,
        feedback: _feedbackController.text.trim().isEmpty
            ? null
            : _feedbackController.text.trim(),
      );

      if (!mounted) {
        return;
      }

      widget.onUpdated(updated);
      setState(() {
        _message = l10n.teacherSubmissionGraded;
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _saving = false;
        });
      }
    }
  }

  Future<void> _download() async {
    final AppLocalizations l10n = AppLocalizations.of(context);

    setState(() {
      _downloading = true;
      _error = null;
      _message = null;
    });

    try {
      final List<int> bytes = await widget.services.learning
          .downloadSubmissionFile(widget.submission.id);
      final String filename = widget.submission.originalFilename ??
          'submission-${widget.submission.id}';
      final String path =
          await saveDownloadedFile(filename: filename, bytes: bytes);

      if (mounted) {
        setState(() {
          _message = l10n.commonDownloaded(path);
        });
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _downloading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final ColorScheme colors = Theme.of(context).colorScheme;
    final generated.SubmissionResponse submission = widget.submission;
    final String status = submissionStatusWire(submission.status);

    return Card(
      elevation: 0,
      color: colors.surfaceContainerLow,
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    l10n.teacherSubmissionStudent(
                      submission.studentId.length > 8
                          ? submission.studentId.substring(0, 8)
                          : submission.studentId,
                    ),
                    style: const TextStyle(fontWeight: FontWeight.w600),
                  ),
                ),
                Chip(label: Text(localizeSubmissionStatus(l10n, status))),
              ],
            ),
            const SizedBox(height: 4),
            Text(
              formatDateTime(submission.submittedAt, widget.localeCode),
              style: Theme.of(context).textTheme.bodySmall,
            ),
            if (submission.isLate)
              Text(
                l10n.teacherSubmissionLate,
                style: TextStyle(color: colors.error),
              ),
            if (submission.textAnswer != null &&
                submission.textAnswer!.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text(
                l10n.teacherSubmissionText,
                style: Theme.of(context).textTheme.labelMedium,
              ),
              const SizedBox(height: 2),
              Text(submission.textAnswer!),
            ],
            if (submission.originalFilename != null) ...[
              const SizedBox(height: 8),
              OutlinedButton.icon(
                key: Key('submission-download-${submission.id}'),
                onPressed: _downloading ? null : _download,
                icon: _downloading
                    ? const SizedBox(
                        width: 16,
                        height: 16,
                        child: CircularProgressIndicator(strokeWidth: 2))
                    : const Icon(Icons.download_outlined),
                label: Text(
                    '${l10n.teacherSubmissionFile}: ${submission.originalFilename}'),
              ),
            ],
            const SizedBox(height: 10),
            ActionErrorBanner(error: _error),
            if (_message != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: InlineMessage(
                  message: _message!,
                  isError: false,
                ),
              ),
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(
                  width: 100,
                  child: TextField(
                    key: Key('submission-score-${submission.id}'),
                    controller: _scoreController,
                    enabled: !_saving,
                    keyboardType: TextInputType.number,
                    decoration: InputDecoration(
                      labelText: l10n.teacherSubmissionGrade,
                      border: const OutlineInputBorder(),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: TextField(
                    key: Key('submission-feedback-${submission.id}'),
                    controller: _feedbackController,
                    enabled: !_saving,
                    decoration: InputDecoration(
                      labelText: l10n.teacherSubmissionFeedback,
                      border: const OutlineInputBorder(),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            FilledButton.icon(
              key: Key('submission-grade-${submission.id}'),
              onPressed: _saving ? null : _grade,
              icon: _saving
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2))
                  : const Icon(Icons.grade_outlined),
              label: Text(l10n.teacherSubmissionGradeButton),
            ),
          ],
        ),
      ),
    );
  }
}
