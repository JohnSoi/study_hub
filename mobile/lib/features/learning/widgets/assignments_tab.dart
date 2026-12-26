/// Вкладка заданий группы и сдачи работ студентом.
library;

import 'package:file_picker/file_picker.dart';
import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../../app/app_scope.dart';
import '../../../core/api/api_error.dart';
import '../../../core/ui/async_content.dart';
import '../../../core/ui/formatters.dart';
import '../../../core/ui/model_labels.dart';
import '../../../l10n/app_localizations.dart';

/// Показывает задания, текущие сдачи и позволяет отправлять/пересдавать работы.
class AssignmentsTab extends StatefulWidget {
  /// Создаёт вкладку заданий.
  const AssignmentsTab({
    super.key,
    required this.assignments,
    required this.submissions,
    required this.localeCode,
    this.highlightedAssignmentId,
  });

  /// Задания группы.
  final List<generated.AssignmentResponse> assignments;

  /// Текущие сдачи студента по UUID задания.
  final Map<String, generated.SubmissionResponse?> submissions;

  /// Код языка форматирования дат.
  final String localeCode;

  /// UUID задания для визуальной подсветки (из push-перехода).
  final String? highlightedAssignmentId;

  @override
  State<AssignmentsTab> createState() => _AssignmentsTabState();
}

class _AssignmentsTabState extends State<AssignmentsTab> {
  final Map<String, TextEditingController> _controllers =
      <String, TextEditingController>{};
  final Map<String, PlatformFile> _files = <String, PlatformFile>{};
  late Map<String, generated.SubmissionResponse?> _submissions;
  String? _savingAssignmentId;
  Object? _error;
  String? _success;

  @override
  void initState() {
    super.initState();
    _submissions =
        Map<String, generated.SubmissionResponse?>.of(widget.submissions);
  }

  @override
  void dispose() {
    for (final TextEditingController controller in _controllers.values) {
      controller.dispose();
    }
    super.dispose();
  }

  TextEditingController _controllerFor(String assignmentId) {
    return _controllers.putIfAbsent(assignmentId, TextEditingController.new);
  }

  Future<void> _pickFile(String assignmentId) async {
    setState(() {
      _error = null;
      _success = null;
    });

    try {
      final PlatformFile? file = await FilePicker.pickFile();

      if (file == null) {
        return;
      }

      if (!mounted) {
        return;
      }

      setState(() {
        _files[assignmentId] = file;
      });
    } catch (_) {
      if (mounted) {
        setState(() {
          _error = const ApiException(code: 'unknown_error');
        });
      }
    }
  }

  Future<void> _submit(generated.AssignmentResponse assignment) async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String text = _controllerFor(assignment.id).text.trim();
    final PlatformFile? file = _files[assignment.id];

    if (text.isEmpty && file == null) {
      setState(() {
        _error = const ApiException(code: 'validation_error');
        _success = null;
      });
      return;
    }

    setState(() {
      _savingAssignmentId = assignment.id;
      _error = null;
      _success = null;
    });

    try {
      final List<int>? fileBytes =
          file == null ? null : await file.readAsBytes();
      final generated.SubmissionResponse submission =
          await scope.services.learning.submitAssignment(
        assignmentId: assignment.id,
        textAnswer: text.isEmpty ? null : text,
        filename: file?.name,
        fileBytes: fileBytes,
      );

      if (!mounted) {
        return;
      }

      setState(() {
        _submissions[assignment.id] = submission;
        _controllerFor(assignment.id).clear();
        _files.remove(assignment.id);
        _success = l10n.learningAssignmentSubmitted;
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
          _savingAssignmentId = null;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final ColorScheme colors = Theme.of(context).colorScheme;

    if (widget.assignments.isEmpty) {
      return Padding(
        padding: const EdgeInsets.all(24),
        child: Text(
          l10n.learningNoAssignments,
          style: Theme.of(context)
              .textTheme
              .bodyMedium
              ?.copyWith(color: colors.onSurfaceVariant),
        ),
      );
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        ActionErrorBanner(error: _error),
        if (_success != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: InlineMessage(
              key: const Key('assignments-success'),
              message: _success!,
              isError: false,
            ),
          ),
        ...widget.assignments.map((generated.AssignmentResponse assignment) {
          final generated.SubmissionResponse? submission =
              _submissions[assignment.id];
          final bool graded = submission != null &&
              submissionStatusWire(submission.status) == 'graded';
          final bool highlighted =
              widget.highlightedAssignmentId == assignment.id;

          return Card(
            key: Key('assignment-card-${assignment.id}'),
            elevation: 0,
            color: highlighted
                ? colors.primaryContainer.withValues(alpha: 0.35)
                : colors.surfaceContainerLow,
            margin: const EdgeInsets.only(bottom: 12),
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    assignment.title,
                    style: Theme.of(context)
                        .textTheme
                        .titleMedium
                        ?.copyWith(fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    '${l10n.learningAssignmentDue(formatDateTime(assignment.dueAt, widget.localeCode))} · '
                    '${l10n.learningAssignmentMaxScore('${assignment.maxScore}')}',
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                  if (assignment.description != null &&
                      assignment.description!.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    Text(assignment.description!),
                  ],
                  const SizedBox(height: 10),
                  _SubmissionStatusBox(
                    assignment: assignment,
                    submission: submission,
                    l10n: l10n,
                  ),
                  if (!graded) ...[
                    const SizedBox(height: 12),
                    TextField(
                      key: Key('assignment-answer-${assignment.id}'),
                      controller: _controllerFor(assignment.id),
                      enabled: _savingAssignmentId != assignment.id,
                      maxLines: 3,
                      decoration: InputDecoration(
                        labelText: l10n.learningAssignmentAnswerLabel,
                        hintText: l10n.learningAssignmentAnswerHint,
                        border: const OutlineInputBorder(),
                      ),
                    ),
                    const SizedBox(height: 8),
                    if (_files[assignment.id] != null)
                      Row(
                        children: [
                          Expanded(
                            child: Text(
                              _files[assignment.id]!.name,
                              overflow: TextOverflow.ellipsis,
                              style: Theme.of(context).textTheme.bodySmall,
                            ),
                          ),
                          TextButton(
                            onPressed: _savingAssignmentId == assignment.id
                                ? null
                                : () => setState(
                                    () => _files.remove(assignment.id)),
                            child: Text(l10n.learningAssignmentRemoveFile),
                          ),
                        ],
                      ),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        OutlinedButton.icon(
                          key: Key('assignment-attach-${assignment.id}'),
                          onPressed: _savingAssignmentId == assignment.id
                              ? null
                              : () => _pickFile(assignment.id),
                          icon: const Icon(Icons.attach_file),
                          label: Text(l10n.learningAssignmentAttachFile),
                        ),
                        FilledButton.icon(
                          key: Key('assignment-submit-${assignment.id}'),
                          onPressed: _savingAssignmentId == assignment.id
                              ? null
                              : () => _submit(assignment),
                          icon: _savingAssignmentId == assignment.id
                              ? const SizedBox(
                                  width: 16,
                                  height: 16,
                                  child:
                                      CircularProgressIndicator(strokeWidth: 2),
                                )
                              : const Icon(Icons.send_outlined),
                          label: Text(
                            submission == null
                                ? l10n.learningAssignmentSubmit
                                : l10n.learningAssignmentResubmit,
                          ),
                        ),
                      ],
                    ),
                  ],
                ],
              ),
            ),
          );
        }),
      ],
    );
  }
}

class _SubmissionStatusBox extends StatelessWidget {
  const _SubmissionStatusBox({
    required this.assignment,
    required this.submission,
    required this.l10n,
  });

  final generated.AssignmentResponse assignment;
  final generated.SubmissionResponse? submission;
  final AppLocalizations l10n;

  @override
  Widget build(BuildContext context) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final generated.SubmissionResponse? data = submission;
    final String status;
    final bool graded;

    if (data == null) {
      status = l10n.learningAssignmentStatusNone;
      graded = false;
    } else if (submissionStatusWire(data.status) == 'graded') {
      status = l10n.learningAssignmentStatusGraded;
      graded = true;
    } else {
      status = l10n.learningAssignmentStatusSubmitted;
      graded = false;
    }

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        color: colors.surfaceContainerHighest.withValues(alpha: 0.5),
        borderRadius: BorderRadius.circular(10),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 4,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Text(status, style: const TextStyle(fontWeight: FontWeight.w600)),
              if (data?.isLate == true)
                Text(l10n.learningAssignmentLate,
                    style: TextStyle(color: colors.error)),
              if (graded && data?.score != null)
                Text(
                  l10n.learningAssignmentScore(
                      '${data!.score}', '${assignment.maxScore}'),
                ),
            ],
          ),
          if (graded &&
              data?.feedback != null &&
              data!.feedback!.isNotEmpty) ...[
            const SizedBox(height: 4),
            Text(l10n.learningAssignmentFeedback(data.feedback!)),
          ],
          if (graded) ...[
            const SizedBox(height: 4),
            Text(
              l10n.learningAssignmentGradedLocked,
              style: Theme.of(context)
                  .textTheme
                  .bodySmall
                  ?.copyWith(color: colors.onSurfaceVariant),
            ),
          ],
        ],
      ),
    );
  }
}
