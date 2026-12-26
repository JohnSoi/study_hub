/// Экран отзывов о курсах и оценки преподавателей студентом.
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

class _CourseOption {
  const _CourseOption({required this.id, required this.title});

  final String id;
  final String title;
}

/// Экран создания отзывов о курсах и выставления оценки преподавателю.
class ReviewsPage extends StatefulWidget {
  /// Создаёт экран отзывов.
  const ReviewsPage({super.key});

  @override
  State<ReviewsPage> createState() => _ReviewsPageState();
}

class _ReviewsPageState extends State<ReviewsPage> {
  final TextEditingController _reviewTextController = TextEditingController();
  final TextEditingController _teacherCommentController =
      TextEditingController();
  final TextEditingController _manualTeacherIdController =
      TextEditingController();

  bool _started = false;
  bool _loading = true;
  Object? _error;
  Object? _actionError;
  String? _success;
  List<_CourseOption> _courses = <_CourseOption>[];
  String? _selectedCourseId;
  List<generated.ReviewResponse> _reviews = <generated.ReviewResponse>[];
  int _reviewRating = 5;
  bool _sendingReview = false;
  List<String> _teacherIds = <String>[];
  String? _selectedTeacherId;
  generated.TeacherRatingSummaryResponse? _teacherSummary;
  generated.TeacherRatingResponse? _ownTeacherRating;
  int _teacherRating = 5;
  bool _savingRating = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    if (!_started) {
      _started = true;
      _loadInitial();
    }
  }

  @override
  void dispose() {
    _reviewTextController.dispose();
    _teacherCommentController.dispose();
    _manualTeacherIdController.dispose();
    super.dispose();
  }

  Future<void> _loadInitial() async {
    final StudyHubScope scope = StudyHubScope.of(context);
    final String cacheScope = scope.session.user?.id ?? 'anonymous';

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final DateTime now = DateTime.now();
      final CachedResult<List<generated.CalendarEventResponse>> calendar =
          await scope.services.schedule.getCalendar(
        cacheScope: cacheScope,
        from: toApiDate(now.subtract(const Duration(days: 365))),
        to: toApiDate(now.add(const Duration(days: 365))),
      );
      final Map<String, _CourseOption> courseMap = <String, _CourseOption>{};
      final Set<String> groupIds = <String>{};

      for (final generated.CalendarEventResponse event in calendar.data) {
        courseMap.putIfAbsent(
          event.courseId,
          () => _CourseOption(id: event.courseId, title: event.courseTitle),
        );
        groupIds.add(event.groupId);
      }

      final List<_CourseOption> courses = courseMap.values.toList()
        ..sort(
            (_CourseOption a, _CourseOption b) => a.title.compareTo(b.title));
      final Set<String> teacherIds = <String>{};

      for (final String groupId in groupIds) {
        try {
          final List<generated.LessonResponse> lessons =
              await scope.services.schedule.getGroupLessons(groupId);

          for (final generated.LessonResponse lesson in lessons) {
            if (lesson.teacherId != null && lesson.teacherId!.isNotEmpty) {
              teacherIds.add(lesson.teacherId!);
            }
          }
        } catch (_) {
          // Список преподавателей не критичен для загрузки отзывов.
        }
      }

      if (!mounted) {
        return;
      }

      final List<String> sortedTeachers = teacherIds.toList()..sort();
      setState(() {
        _courses = courses;
        _selectedCourseId = courses.isEmpty ? null : courses.first.id;
        _teacherIds = sortedTeachers;
        _selectedTeacherId =
            sortedTeachers.isEmpty ? null : sortedTeachers.first;
        _loading = false;
      });

      if (_selectedCourseId != null) {
        await _loadReviews();
      }

      if (_selectedTeacherId != null) {
        await _loadTeacher(_selectedTeacherId!);
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
          _loading = false;
        });
      }
    }
  }

  Future<void> _loadReviews() async {
    final String? courseId = _selectedCourseId;

    if (courseId == null) {
      return;
    }

    try {
      final List<generated.ReviewResponse> reviews =
          await StudyHubScope.of(context)
              .services
              .feedback
              .getCourseReviews(courseId);

      if (mounted) {
        setState(() {
          _reviews = reviews;
        });
      }
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    }
  }

  Future<void> _selectCourse(String? courseId) async {
    if (courseId == null || courseId == _selectedCourseId) {
      return;
    }

    setState(() {
      _selectedCourseId = courseId;
      _actionError = null;
      _success = null;
    });
    await _loadReviews();
  }

  Future<void> _sendReview() async {
    final String? courseId = _selectedCourseId;
    final String text = _reviewTextController.text.trim();

    if (courseId == null || text.isEmpty) {
      setState(() {
        _actionError = const ApiException(code: 'validation_error');
        _success = null;
      });
      return;
    }

    setState(() {
      _sendingReview = true;
      _actionError = null;
      _success = null;
    });

    try {
      await StudyHubScope.of(context).services.feedback.createCourseReview(
            courseId: courseId,
            rating: _reviewRating,
            text: text,
          );

      if (!mounted) {
        return;
      }

      final AppLocalizations l10n = AppLocalizations.of(context);
      _reviewTextController.clear();
      setState(() {
        _success = l10n.reviewsCreated;
      });
      await _loadReviews();
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _sendingReview = false;
        });
      }
    }
  }

  Future<void> _loadTeacher(String teacherId) async {
    if (teacherId.trim().isEmpty) {
      setState(() {
        _actionError = const ApiException(code: 'validation_error');
      });
      return;
    }

    setState(() {
      _actionError = null;
      _success = null;
    });

    try {
      final StudyHubScope scope = StudyHubScope.of(context);
      final generated.TeacherRatingSummaryResponse summary = await scope
          .services.feedback
          .getTeacherRatingSummary(teacherId.trim());
      final generated.TeacherRatingResponse? own =
          await scope.services.feedback.getOwnTeacherRating(teacherId.trim());

      if (!mounted) {
        return;
      }

      setState(() {
        _teacherSummary = summary;
        _ownTeacherRating = own;
        _teacherRating = own?.rating ?? 5;
        _teacherCommentController.text = own?.comment ?? '';
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _teacherSummary = null;
          _ownTeacherRating = null;
          _actionError = error;
        });
      }
    }
  }

  Future<void> _saveTeacherRating() async {
    final String teacherId =
        _selectedTeacherId ?? _manualTeacherIdController.text.trim();

    if (teacherId.isEmpty) {
      setState(() {
        _actionError = const ApiException(code: 'validation_error');
        _success = null;
      });
      return;
    }

    setState(() {
      _savingRating = true;
      _actionError = null;
      _success = null;
    });

    try {
      await StudyHubScope.of(context).services.feedback.upsertTeacherRating(
            teacherId: teacherId,
            rating: _teacherRating,
            comment: _teacherCommentController.text.trim().isEmpty
                ? null
                : _teacherCommentController.text.trim(),
          );

      if (!mounted) {
        return;
      }

      final AppLocalizations l10n = AppLocalizations.of(context);
      setState(() {
        _success = l10n.reviewsRatingSaved;
      });
      await _loadTeacher(teacherId);
    } catch (error) {
      if (mounted) {
        setState(() {
          _actionError = error;
        });
      }
    } finally {
      if (mounted) {
        setState(() {
          _savingRating = false;
        });
      }
    }
  }

  Widget _ratingSelector(int value, ValueChanged<int> onChanged) {
    return Wrap(
      spacing: 8,
      children: <int>[5, 4, 3, 2, 1]
          .map(
            (int rating) => ChoiceChip(
              label: Text('$rating'),
              selected: value == rating,
              onSelected: (_) => onChanged(rating),
            ),
          )
          .toList(),
    );
  }

  Widget _courseReviewsSection(BuildContext context, AppLocalizations l10n) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String locale = StudyHubScope.of(context).settings.localeCode;

    if (_courses.isEmpty) {
      return Card(
        elevation: 0,
        color: colors.surfaceContainerLow,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Text(l10n.reviewsNoCourses),
        ),
      );
    }

    return Card(
      elevation: 0,
      color: colors.surfaceContainerLow,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              l10n.reviewsMyReviews,
              style: Theme.of(context)
                  .textTheme
                  .titleMedium
                  ?.copyWith(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 10),
            DropdownButton<String>(
              key: const Key('reviews-course-selector'),
              value: _selectedCourseId,
              isExpanded: true,
              items: _courses
                  .map(
                    (_CourseOption course) => DropdownMenuItem<String>(
                      value: course.id,
                      child:
                          Text(course.title, overflow: TextOverflow.ellipsis),
                    ),
                  )
                  .toList(),
              onChanged: _selectCourse,
            ),
            const SizedBox(height: 10),
            Text(l10n.reviewsRating),
            const SizedBox(height: 4),
            _ratingSelector(_reviewRating,
                (int value) => setState(() => _reviewRating = value)),
            const SizedBox(height: 10),
            TextField(
              key: const Key('review-text'),
              controller: _reviewTextController,
              maxLines: 3,
              decoration: InputDecoration(
                labelText: l10n.reviewsText,
                border: const OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 10),
            FilledButton.icon(
              key: const Key('review-submit'),
              onPressed: _sendingReview ? null : _sendReview,
              icon: _sendingReview
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2))
                  : const Icon(Icons.send_outlined),
              label: Text(l10n.reviewsSend),
            ),
            const SizedBox(height: 14),
            if (_reviews.isEmpty)
              Text(l10n.reviewsNoReviews)
            else
              ..._reviews.map(
                (generated.ReviewResponse review) => Container(
                  margin: const EdgeInsets.only(bottom: 8),
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: colors.surfaceContainerHighest,
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Expanded(
                            child: Text(
                              '${l10n.reviewsRating}: ${review.rating}/5',
                              style:
                                  const TextStyle(fontWeight: FontWeight.w600),
                            ),
                          ),
                          Text(
                            localizeModerationStatus(
                                l10n, moderationStatusWire(review.status)),
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      Text(review.text),
                      const SizedBox(height: 4),
                      Text(
                        formatDateTime(review.createdAt, locale),
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _teacherRatingSection(BuildContext context, AppLocalizations l10n) {
    final ColorScheme colors = Theme.of(context).colorScheme;
    final String locale = StudyHubScope.of(context).settings.localeCode;
    final generated.TeacherRatingSummaryResponse? summary = _teacherSummary;
    final String average = summary == null
        ? '—'
        : formatAverage(
            summary.averageRating ?? summary.publicAverageRating, locale);
    final bool hasOwnComment = _ownTeacherRating?.comment != null &&
        _ownTeacherRating!.comment!.isNotEmpty;

    return Card(
      elevation: 0,
      color: colors.surfaceContainerLow,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              l10n.reviewsTeacherTitle,
              style: Theme.of(context)
                  .textTheme
                  .titleMedium
                  ?.copyWith(fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 10),
            if (_teacherIds.isNotEmpty)
              DropdownButton<String>(
                key: const Key('reviews-teacher-selector'),
                value: _selectedTeacherId,
                isExpanded: true,
                items: _teacherIds
                    .map(
                      (String teacherId) => DropdownMenuItem<String>(
                        value: teacherId,
                        child: Text(
                            '${l10n.reviewsTeacherId}: ${teacherId.substring(0, 8)}…'),
                      ),
                    )
                    .toList(),
                onChanged: (String? value) {
                  if (value == null) {
                    return;
                  }

                  setState(() {
                    _selectedTeacherId = value;
                  });
                  _loadTeacher(value);
                },
              )
            else
              Row(
                children: [
                  Expanded(
                    child: TextField(
                      key: const Key('reviews-teacher-id'),
                      controller: _manualTeacherIdController,
                      decoration: InputDecoration(
                        labelText: l10n.reviewsTeacherId,
                        border: const OutlineInputBorder(),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  FilledButton.tonal(
                    key: const Key('reviews-teacher-load'),
                    onPressed: () =>
                        _loadTeacher(_manualTeacherIdController.text.trim()),
                    child: Text(l10n.reviewsLoadTeacher),
                  ),
                ],
              ),
            if (summary != null) ...[
              const SizedBox(height: 10),
              Text(l10n.reviewsTeacherAverage(average)),
              Text(l10n.reviewsTeacherCount('${summary.ratingsCount}')),
              if (!summary.enoughRatings)
                Text(
                  l10n.reviewsTeacherPublicNotEnough(
                      '${summary.minRatingsCount}'),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              if (summary.approvedComments.isEmpty)
                Text(l10n.reviewsNoTeacherComments,
                    style: Theme.of(context).textTheme.bodySmall)
              else
                ...summary.approvedComments.map(
                  (String comment) => Text('«$comment»',
                      style: Theme.of(context).textTheme.bodySmall),
                ),
            ],
            if (hasOwnComment && _ownTeacherRating?.commentStatus != null) ...[
              const SizedBox(height: 6),
              Text(
                '${l10n.reviewsComment}: '
                '${localizeModerationStatus(l10n, moderationStatusWire(_ownTeacherRating!.commentStatus!))}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
            const SizedBox(height: 10),
            Text(l10n.reviewsRating),
            const SizedBox(height: 4),
            _ratingSelector(_teacherRating,
                (int value) => setState(() => _teacherRating = value)),
            const SizedBox(height: 10),
            TextField(
              key: const Key('teacher-comment'),
              controller: _teacherCommentController,
              maxLines: 2,
              decoration: InputDecoration(
                labelText: l10n.reviewsComment,
                border: const OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 10),
            FilledButton.icon(
              key: const Key('teacher-rating-save'),
              onPressed: _savingRating ? null : _saveTeacherRating,
              icon: _savingRating
                  ? const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2))
                  : const Icon(Icons.save_outlined),
              label: Text(l10n.reviewsSaveRating),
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
        title: Text(l10n.reviewsTitle),
        actions: [
          SettingsActionButton(settings: scope.settings),
        ],
      ),
      body: SafeArea(
        child: _loading
            ? const Center(child: CircularProgressIndicator())
            : _error != null
                ? Padding(
                    padding: const EdgeInsets.all(16),
                    child: SingleChildScrollView(
                      child: AsyncContent<List<_CourseOption>>(
                        loading: false,
                        error: _error,
                        value: const <_CourseOption>[],
                        onRetry: _loadInitial,
                        builder:
                            (BuildContext context, List<_CourseOption> value) =>
                                const SizedBox.shrink(),
                      ),
                    ),
                  )
                : ListView(
                    padding: const EdgeInsets.all(16),
                    children: [
                      ActionErrorBanner(error: _actionError),
                      if (_success != null)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 12),
                          child: InlineMessage(
                            key: const Key('reviews-success'),
                            message: _success!,
                            isError: false,
                          ),
                        ),
                      _courseReviewsSection(context, l10n),
                      const SizedBox(height: 12),
                      _teacherRatingSection(context, l10n),
                    ],
                  ),
      ),
    );
  }
}
