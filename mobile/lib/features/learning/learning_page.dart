/// Экран обучения студента: курс, материалы, задания и тесты.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../app/app_scope.dart';
import '../../core/api/api_error.dart';
import '../../core/api/app_models.dart';
import '../../core/api/date_utils.dart';
import '../../core/settings/app_settings.dart';
import '../../core/ui/async_content.dart';
import '../../l10n/app_localizations.dart';
import '../settings/settings_action_button.dart';
import 'widgets/assignments_tab.dart';
import 'widgets/course_topics_tab.dart';
import 'widgets/materials_tab.dart';
import 'widgets/quizzes_tab.dart';

class _GroupOption {
  const _GroupOption({
    required this.id,
    required this.title,
    required this.courseTitle,
  });

  final String id;
  final String title;
  final String courseTitle;
}

/// Экран учебного контента выбранной группы с вкладками курса и заданий.
class LearningPage extends StatefulWidget {
  /// Создаёт экран обучения.
  const LearningPage({
    super.key,
    this.initialTab,
    this.initialAssignmentId,
    this.initialQuizId,
  });

  /// Идентификатор начальной вкладки (`course`, `materials`, `assignments`, `quizzes`).
  final String? initialTab;

  /// UUID задания для подсветки (из push-перехода).
  final String? initialAssignmentId;

  /// UUID теста для подсветки (из push-перехода).
  final String? initialQuizId;

  @override
  State<LearningPage> createState() => _LearningPageState();
}

class _LearningPageState extends State<LearningPage>
    with SingleTickerProviderStateMixin {
  late final TabController _tabController;

  List<_GroupOption> _groups = <_GroupOption>[];
  String? _selectedGroupId;
  List<generated.LessonResponse> _lessons = <generated.LessonResponse>[];
  List<generated.MaterialResponse> _materials = <generated.MaterialResponse>[];
  List<generated.AssignmentResponse> _assignments =
      <generated.AssignmentResponse>[];
  Map<String, generated.SubmissionResponse?> _submissions =
      <String, generated.SubmissionResponse?>{};
  List<generated.QuizResponse> _quizzes = <generated.QuizResponse>[];
  bool _loadingGroups = true;
  bool _loadingContent = false;
  bool _contentFromCache = false;
  bool _started = false;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(
      length: 4,
      vsync: this,
      initialIndex: _tabIndexFromName(widget.initialTab),
    );
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  int _tabIndexFromName(String? name) {
    switch (name) {
      case 'materials':
        return 1;
      case 'assignments':
        return 2;
      case 'quizzes':
        return 3;
      default:
        return 0;
    }
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _loadGroups();
    }
  }

  String get _cacheScope =>
      StudyHubScope.of(context).session.user?.id ?? 'anonymous';

  Future<void> _loadGroups() async {
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _loadingGroups = true;
      _error = null;
    });

    try {
      final DateTime now = DateTime.now();
      final CachedResult<List<generated.CalendarEventResponse>> result =
          await scope.services.schedule.getCalendar(
        cacheScope: _cacheScope,
        from: toApiDate(now.subtract(const Duration(days: 365))),
        to: toApiDate(now.add(const Duration(days: 365))),
      );
      final Map<String, _GroupOption> map = <String, _GroupOption>{};

      for (final generated.CalendarEventResponse event in result.data) {
        map.putIfAbsent(
          event.groupId,
          () => _GroupOption(
            id: event.groupId,
            title: event.groupTitle,
            courseTitle: event.courseTitle,
          ),
        );
      }

      final List<_GroupOption> groups = map.values.toList()
        ..sort(
          (_GroupOption a, _GroupOption b) => '${a.courseTitle} ${a.title}'
              .compareTo('${b.courseTitle} ${b.title}'),
        );

      if (!mounted) {
        return;
      }

      setState(() {
        _groups = groups;
        _loadingGroups = false;
      });

      if (groups.isEmpty) {
        return;
      }

      final String? resolvedGroupId = await _resolveInitialGroup(groups);

      if (!mounted) {
        return;
      }

      setState(() {
        _selectedGroupId = resolvedGroupId ?? groups.first.id;
      });
      await _loadGroupContent(_selectedGroupId!);
    } catch (error) {
      if (!mounted) {
        return;
      }

      setState(() {
        _error = error;
        _loadingGroups = false;
      });
    }
  }

  Future<String?> _resolveInitialGroup(List<_GroupOption> groups) async {
    final StudyHubScope scope = StudyHubScope.of(context);

    if (widget.initialAssignmentId != null) {
      for (final _GroupOption group in groups) {
        try {
          final CachedResult<List<generated.AssignmentResponse>> result =
              await scope.services.learning.getGroupAssignments(
            cacheScope: _cacheScope,
            groupId: group.id,
          );

          if (result.data.any((generated.AssignmentResponse item) =>
              item.id == widget.initialAssignmentId)) {
            return group.id;
          }
        } catch (_) {
          // Пробуем следующую группу.
        }
      }
    }

    if (widget.initialQuizId != null) {
      for (final _GroupOption group in groups) {
        try {
          final List<generated.QuizResponse> quizzes =
              await scope.services.learning.getGroupQuizzes(group.id);

          if (quizzes.any((generated.QuizResponse item) =>
              item.id == widget.initialQuizId)) {
            return group.id;
          }
        } catch (_) {
          // Пробуем следующую группу.
        }
      }
    }

    return null;
  }

  Future<void> _selectGroup(String? groupId) async {
    if (groupId == null || groupId == _selectedGroupId || _loadingContent) {
      return;
    }

    setState(() {
      _selectedGroupId = groupId;
    });
    await _loadGroupContent(groupId);
  }

  Future<List<T>> _loadOptional<T>(
    Future<List<T>> Function() loader,
    void Function() markOffline,
  ) async {
    try {
      return await loader();
    } on ApiException catch (error) {
      if (error.isTransportError) {
        markOffline();
        return <T>[];
      }

      rethrow;
    }
  }

  Future<void> _loadGroupContent(String groupId) async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String cacheScope = _cacheScope;

    setState(() {
      _loadingContent = true;
      _error = null;
      _contentFromCache = false;
    });

    try {
      bool offline = false;
      final Future<List<generated.LessonResponse>> lessonsFuture =
          _loadOptional<generated.LessonResponse>(
        () => scope.services.schedule.getGroupLessons(groupId),
        () => offline = true,
      );
      final Future<List<generated.MaterialResponse>> materialsFuture =
          _loadOptional<generated.MaterialResponse>(
        () => scope.services.learning.getGroupMaterials(groupId),
        () => offline = true,
      );
      final Future<CachedResult<List<generated.AssignmentResponse>>>
          assignmentsFuture = scope.services.learning
              .getGroupAssignments(cacheScope: cacheScope, groupId: groupId);
      final Future<List<generated.QuizResponse>> quizzesFuture =
          _loadOptional<generated.QuizResponse>(
        () => scope.services.learning.getGroupQuizzes(groupId),
        () => offline = true,
      );

      final List<generated.LessonResponse> lessons = await lessonsFuture;
      final List<generated.MaterialResponse> materials = await materialsFuture;
      final CachedResult<List<generated.AssignmentResponse>> assignmentsResult =
          await assignmentsFuture;
      final List<generated.QuizResponse> quizzes = await quizzesFuture;
      final Map<String, generated.SubmissionResponse?> submissions =
          <String, generated.SubmissionResponse?>{};
      bool submissionsFromCache = false;

      await Future.wait(
        assignmentsResult.data
            .map((generated.AssignmentResponse assignment) async {
          try {
            final CachedResult<generated.SubmissionResponse?> submissionResult =
                await scope.services.learning.getOwnSubmission(
              cacheScope: cacheScope,
              assignmentId: assignment.id,
            );
            submissions[assignment.id] = submissionResult.data;
            submissionsFromCache =
                submissionsFromCache || submissionResult.fromCache;
          } catch (_) {
            submissions[assignment.id] = null;
          }
        }),
      );

      if (!mounted) {
        return;
      }

      final List<generated.AssignmentResponse> sortedAssignments =
          List<generated.AssignmentResponse>.of(
        assignmentsResult.data,
      )..sort(
              (generated.AssignmentResponse a, generated.AssignmentResponse b) {
                if (widget.initialAssignmentId != null) {
                  if (a.id == widget.initialAssignmentId) {
                    return -1;
                  }

                  if (b.id == widget.initialAssignmentId) {
                    return 1;
                  }
                }

                return a.dueAt.compareTo(b.dueAt);
              },
            );
      final List<generated.QuizResponse> sortedQuizzes =
          List<generated.QuizResponse>.of(quizzes)
            ..sort(
              (generated.QuizResponse a, generated.QuizResponse b) {
                if (widget.initialQuizId != null) {
                  if (a.id == widget.initialQuizId) {
                    return -1;
                  }

                  if (b.id == widget.initialQuizId) {
                    return 1;
                  }
                }

                return a.title.compareTo(b.title);
              },
            );
      final List<generated.MaterialResponse> sortedMaterials =
          List<generated.MaterialResponse>.of(materials)
            ..sort(
                (generated.MaterialResponse a, generated.MaterialResponse b) =>
                    a.title.compareTo(b.title));

      setState(() {
        _lessons = lessons;
        _materials = sortedMaterials;
        _assignments = sortedAssignments;
        _submissions = submissions;
        _quizzes = sortedQuizzes;
        _contentFromCache =
            assignmentsResult.fromCache || submissionsFromCache || offline;
        _loadingContent = false;
      });
    } catch (error) {
      if (!mounted) {
        return;
      }

      setState(() {
        _error = error;
        _loadingContent = false;
      });
    }
  }

  Widget _contentBody(AppLocalizations l10n, AppSettings settings) {
    if (_loadingGroups) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null && _selectedGroupId == null) {
      return Padding(
        padding: const EdgeInsets.all(16),
        child: SingleChildScrollView(
          child: AsyncContent<List<generated.LessonResponse>>(
            loading: false,
            error: _error,
            value: const <generated.LessonResponse>[],
            onRetry: _loadGroups,
            builder:
                (BuildContext context, List<generated.LessonResponse> value) =>
                    const SizedBox.shrink(),
          ),
        ),
      );
    }

    if (_groups.isEmpty) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Text(
            l10n.learningNoGroups,
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                  color: Theme.of(context).colorScheme.onSurfaceVariant,
                ),
          ),
        ),
      );
    }

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
          child: Card(
            elevation: 0,
            color: Theme.of(context).colorScheme.surfaceContainerLow,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              child: Row(
                children: [
                  Text('${l10n.learningGroup}: '),
                  const SizedBox(width: 8),
                  Expanded(
                    child: DropdownButton<String>(
                      key: const Key('learning-group-selector'),
                      value: _selectedGroupId,
                      isExpanded: true,
                      underline: const SizedBox.shrink(),
                      items: _groups
                          .map(
                            (_GroupOption group) => DropdownMenuItem<String>(
                              value: group.id,
                              child: Text(
                                '${group.courseTitle} — ${group.title}',
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                          )
                          .toList(),
                      onChanged: _loadingContent ? null : _selectGroup,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
        if (_contentFromCache)
          const Padding(
            padding: EdgeInsets.fromLTRB(16, 8, 16, 0),
            child: OfflineBanner(),
          ),
        TabBar(
          controller: _tabController,
          isScrollable: true,
          tabs: [
            Tab(text: l10n.learningTabCourse),
            Tab(text: l10n.learningTabMaterials),
            Tab(text: l10n.learningTabAssignments),
            Tab(text: l10n.learningTabQuizzes),
          ],
        ),
        Expanded(
          child: _loadingContent
              ? const Center(child: CircularProgressIndicator())
              : _error != null
                  ? SingleChildScrollView(
                      padding: const EdgeInsets.all(16),
                      child: AsyncContent<List<generated.LessonResponse>>(
                        loading: false,
                        error: _error,
                        value: const <generated.LessonResponse>[],
                        onRetry: () => _loadGroupContent(_selectedGroupId!),
                        builder: (BuildContext context,
                                List<generated.LessonResponse> value) =>
                            const SizedBox.shrink(),
                      ),
                    )
                  : TabBarView(
                      controller: _tabController,
                      children: [
                        CourseTopicsTab(
                          key: ValueKey<String>('topics-$_selectedGroupId'),
                          lessons: _lessons,
                        ),
                        MaterialsTab(
                          key: ValueKey<String>('materials-$_selectedGroupId'),
                          materials: _materials,
                        ),
                        AssignmentsTab(
                          key:
                              ValueKey<String>('assignments-$_selectedGroupId'),
                          assignments: _assignments,
                          submissions: _submissions,
                          highlightedAssignmentId: widget.initialAssignmentId,
                          localeCode: settings.localeCode,
                        ),
                        QuizzesTab(
                          key: ValueKey<String>('quizzes-$_selectedGroupId'),
                          quizzes: _quizzes,
                          highlightedQuizId: widget.initialQuizId,
                          localeCode: settings.localeCode,
                        ),
                      ],
                    ),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);

    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.learningTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
        ],
      ),
      body: SafeArea(
        child: _contentBody(l10n, scope.settings),
      ),
    );
  }
}
