/// Экран преподавателя: задания группы, создание и проверка сдач.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/api_error.dart';
import '../../core/api/app_models.dart';
import '../../core/ui/async_content.dart';
import '../../core/ui/formatters.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';
import 'teacher_submissions_sheet.dart';

/// Показывает задания выбранной группы и открывает проверку сдач.
class TeacherAssignmentsPage extends StatefulWidget {
  /// Создаёт экран заданий преподавателя.
  const TeacherAssignmentsPage({
    super.key,
    this.initialAssignmentId,
  });

  /// UUID задания для подсветки и открытия сдач (из push-перехода).
  final String? initialAssignmentId;

  @override
  State<TeacherAssignmentsPage> createState() => _TeacherAssignmentsPageState();
}

class _TeacherAssignmentsPageState extends State<TeacherAssignmentsPage> {
  final TextEditingController _titleController = TextEditingController();
  final TextEditingController _descriptionController = TextEditingController();
  final TextEditingController _maxScoreController =
      TextEditingController(text: '100');

  bool _started = false;
  bool _loadingGroups = true;
  bool _loadingAssignments = false;
  bool _creating = false;
  bool _autoOpened = false;
  Object? _error;
  Object? _actionError;
  String? _success;
  List<generated.GroupResponse> _groups = <generated.GroupResponse>[];
  String? _selectedGroupId;
  List<generated.AssignmentResponse> _assignments =
      <generated.AssignmentResponse>[];
  bool _allowLate = false;
  late DateTime _dueAt;

  @override
  void initState() {
    super.initState();
    final DateTime now = DateTime.now();
    _dueAt = DateTime(now.year, now.month, now.day, 18, 0)
        .add(const Duration(days: 1));
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _initialize();
    }
  }

  @override
  void dispose() {
    _titleController.dispose();
    _descriptionController.dispose();
    _maxScoreController.dispose();
    super.dispose();
  }

  String get _cacheScope =>
      StudyHubScope.of(context).session.user?.id ?? 'anonymous';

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

      String? groupId = groups.isEmpty ? null : groups.first.id;

      if (widget.initialAssignmentId != null) {
        for (final generated.GroupResponse group in groups) {
          try {
            final CachedResult<List<generated.AssignmentResponse>> result =
                await scope.services.learning.getGroupAssignments(
              cacheScope: _cacheScope,
              groupId: group.id,
            );

            if (result.data.any(
              (generated.AssignmentResponse item) =>
                  item.id == widget.initialAssignmentId,
            )) {
              groupId = group.id;
              break;
            }
          } catch (_) {
            // Пробуем следующую группу.
          }
        }
      }

      setState(() {
        _groups = groups;
        _selectedGroupId = groupId;
        _loadingGroups = false;
      });

      if (groupId != null) {
        await _loadAssignments(groupId);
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

  Future<void> _loadAssignments(String groupId) async {
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _loadingAssignments = true;
      _error = null;
      _actionError = null;
    });

    try {
      final CachedResult<List<generated.AssignmentResponse>> result =
          await scope.services.learning
              .getGroupAssignments(cacheScope: _cacheScope, groupId: groupId);

      if (!mounted) {
        return;
      }

      final List<generated.AssignmentResponse> sorted =
          List<generated.AssignmentResponse>.of(result.data)
            ..sort((generated.AssignmentResponse a,
                generated.AssignmentResponse b) {
              if (widget.initialAssignmentId != null) {
                if (a.id == widget.initialAssignmentId) {
                  return -1;
                }

                if (b.id == widget.initialAssignmentId) {
                  return 1;
                }
              }

              return b.dueAt.compareTo(a.dueAt);
            });

      setState(() {
        _assignments = sorted;
        _loadingAssignments = false;
      });

      if (!_autoOpened && widget.initialAssignmentId != null) {
        _autoOpened = true;

        for (final generated.AssignmentResponse assignment in sorted) {
          if (assignment.id == widget.initialAssignmentId) {
            WidgetsBinding.instance.addPostFrameCallback((_) {
              if (mounted) {
                _openSubmissions(assignment);
              }
            });
            break;
          }
        }
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loadingAssignments = false;
        });
      }
    }
  }

  Future<void> _selectGroup(String? groupId) async {
    if (groupId == null || groupId == _selectedGroupId || _loadingAssignments) {
      return;
    }

    setState(() {
      _selectedGroupId = groupId;
      _success = null;
    });
    await _loadAssignments(groupId);
  }

  Future<void> _pickDueDate() async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: _dueAt,
      firstDate: DateTime(2020),
      lastDate: DateTime(2100),
    );

    if (picked == null || !mounted) {
      return;
    }

    setState(() {
      _dueAt = DateTime(
          picked.year, picked.month, picked.day, _dueAt.hour, _dueAt.minute);
    });
  }

  Future<void> _pickDueTime() async {
    final TimeOfDay? picked = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(_dueAt),
    );

    if (picked == null || !mounted) {
      return;
    }

    setState(() {
      _dueAt = DateTime(
          _dueAt.year, _dueAt.month, _dueAt.day, picked.hour, picked.minute);
    });
  }

  Future<void> _createAssignment() async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final String? groupId = _selectedGroupId;
    final String title = _titleController.text.trim();
    final int? maxScore = int.tryParse(_maxScoreController.text.trim());

    if (groupId == null || title.isEmpty || maxScore == null || maxScore <= 0) {
      setState(() {
        _actionError = const ApiException(code: 'validation_error');
        _success = null;
      });
      return;
    }

    setState(() {
      _creating = true;
      _actionError = null;
      _success = null;
    });

    try {
      await scope.services.learning.createAssignment(
        groupId: groupId,
        title: title,
        description: _descriptionController.text.trim().isEmpty
            ? null
            : _descriptionController.text.trim(),
        dueAt: _dueAt.toUtc(),
        maxScore: maxScore,
        allowLate: _allowLate,
      );

      if (!mounted) {
        return;
      }

      _titleController.clear();
      _descriptionController.clear();
      _maxScoreController.text = '100';
      setState(() {
        _allowLate = false;
        _success = l10n.teacherAssignmentCreated;
      });
      await _loadAssignments(groupId);
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _creating = false;
        });
      }
    }
  }

  Future<void> _openSubmissions(generated.AssignmentResponse assignment) async {
    final StudyHubScope scope = StudyHubScope.of(context);

    await showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (BuildContext sheetContext) => TeacherSubmissionsSheet(
        assignment: assignment,
        services: scope.services,
        localeCode: scope.settings.localeCode,
      ),
    );
  }

  Widget _assignmentCard(BuildContext context, AppLocalizations l10n,
      generated.AssignmentResponse assignment) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String locale = StudyHubScope.of(context).settings.localeCode;
    final bool highlighted = widget.initialAssignmentId == assignment.id;

    return Card(
      key: Key('teacher-assignment-${assignment.id}'),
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
            Text(
              assignment.title,
              style: Theme.of(context)
                  .textTheme
                  .titleMedium
                  ?.copyWith(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 4),
            Text(
              '${l10n.learningAssignmentDue(formatDateTime(assignment.dueAt, locale))} · '
              '${l10n.learningAssignmentMaxScore('${assignment.maxScore}')}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
            if (assignment.description != null &&
                assignment.description!.isNotEmpty) ...[
              const SizedBox(height: 6),
              Text(assignment.description!),
            ],
            const SizedBox(height: 10),
            FilledButton.tonalIcon(
              key: Key('teacher-open-submissions-${assignment.id}'),
              onPressed: () => _openSubmissions(assignment),
              icon: const Icon(Icons.assignment_turned_in_outlined),
              label: Text(l10n.teacherAssignmentSubmissions),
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
    final String locale = scope.settings.localeCode;

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.teacherAssignmentsTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
          IconButton(
            key: const Key('teacher-assignments-refresh'),
            onPressed: _loadingAssignments || _selectedGroupId == null
                ? null
                : () => _loadAssignments(_selectedGroupId!),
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
                          key: const Key('teacher-assignment-group'),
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
                          onChanged: _loadingAssignments ? null : _selectGroup,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Card(
                elevation: 0,
                color: Theme.of(context).colorScheme.surfaceContainerLow,
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        l10n.teacherAssignmentsCreateTitle,
                        style: Theme.of(context)
                            .textTheme
                            .titleMedium
                            ?.copyWith(fontWeight: FontWeight.w700),
                      ),
                      const SizedBox(height: 10),
                      TextField(
                        key: const Key('assignment-create-title'),
                        controller: _titleController,
                        decoration: InputDecoration(
                          labelText: l10n.teacherAssignmentTitle,
                          border: const OutlineInputBorder(),
                        ),
                      ),
                      const SizedBox(height: 10),
                      TextField(
                        key: const Key('assignment-create-description'),
                        controller: _descriptionController,
                        maxLines: 2,
                        decoration: InputDecoration(
                          labelText: l10n.teacherAssignmentDescription,
                          border: const OutlineInputBorder(),
                        ),
                      ),
                      const SizedBox(height: 10),
                      Text(
                          '${l10n.teacherAssignmentDue}: ${formatDateTime(_dueAt, locale)}'),
                      Wrap(
                        spacing: 8,
                        runSpacing: 8,
                        children: [
                          OutlinedButton.icon(
                            key: const Key('assignment-due-date'),
                            onPressed: _pickDueDate,
                            icon: const Icon(Icons.event_outlined),
                            label: Text(l10n.teacherAssignmentDue),
                          ),
                          OutlinedButton.icon(
                            key: const Key('assignment-due-time'),
                            onPressed: _pickDueTime,
                            icon: const Icon(Icons.access_time),
                            label: Text(formatTime(_dueAt, locale)),
                          ),
                        ],
                      ),
                      const SizedBox(height: 10),
                      TextField(
                        key: const Key('assignment-create-max-score'),
                        controller: _maxScoreController,
                        keyboardType: TextInputType.number,
                        decoration: InputDecoration(
                          labelText: l10n.teacherAssignmentMaxScore,
                          border: const OutlineInputBorder(),
                        ),
                      ),
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        value: _allowLate,
                        onChanged: _creating
                            ? null
                            : (bool value) {
                                setState(() {
                                  _allowLate = value;
                                });
                              },
                        title: Text(l10n.teacherAssignmentAllowLate),
                      ),
                      const SizedBox(height: 6),
                      FilledButton.icon(
                        key: const Key('assignment-create-submit'),
                        onPressed: _creating ? null : _createAssignment,
                        icon: _creating
                            ? const SizedBox(
                                width: 16,
                                height: 16,
                                child:
                                    CircularProgressIndicator(strokeWidth: 2),
                              )
                            : const Icon(Icons.add_task),
                        label: Text(l10n.teacherAssignmentCreate),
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
                    key: const Key('teacher-assignment-success'),
                    message: _success!,
                    isError: false,
                  ),
                ),
              if (_loadingAssignments)
                const Padding(
                  padding: EdgeInsets.symmetric(vertical: 32),
                  child: Center(child: CircularProgressIndicator()),
                )
              else if (_error != null)
                AsyncContent<List<generated.AssignmentResponse>>(
                  loading: false,
                  error: _error,
                  value: const <generated.AssignmentResponse>[],
                  onRetry: () => _loadAssignments(_selectedGroupId!),
                  builder: (BuildContext context,
                          List<generated.AssignmentResponse> value) =>
                      const SizedBox.shrink(),
                )
              else if (_assignments.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 24),
                  child: Text(l10n.learningNoAssignments,
                      textAlign: TextAlign.center),
                )
              else
                ..._assignments.map((generated.AssignmentResponse item) =>
                    _assignmentCard(context, l10n, item)),
            ],
          ],
        ),
      ),
    );
  }
}
