/// Вкладка курса с прогрессом по темам плана.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../../core/ui/model_labels.dart';
import '../../../l10n/app_localizations.dart';

class _TopicProgress {
  const _TopicProgress({
    required this.id,
    required this.title,
    required this.position,
    required this.completed,
  });

  final String id;
  final String title;
  final int position;
  final bool completed;
}

/// Показывает темы курса и отмечает пройденные (проведённые) темы.
class CourseTopicsTab extends StatelessWidget {
  /// Создаёт вкладку курса.
  const CourseTopicsTab({super.key, required this.lessons});

  /// Занятия группы, по которым вычисляется прогресс тем.
  final List<generated.LessonResponse> lessons;

  List<_TopicProgress> _buildTopics() {
    final Map<String, _TopicProgress> map = <String, _TopicProgress>{};

    for (final generated.LessonResponse lesson in lessons) {
      final bool held = lessonStatusWire(lesson.status) == 'held';
      final _TopicProgress? existing = map[lesson.planItemId];

      if (existing == null) {
        map[lesson.planItemId] = _TopicProgress(
          id: lesson.planItemId,
          title: lesson.planItemTitle,
          position: lesson.planItemPosition,
          completed: held,
        );
      } else if (held && !existing.completed) {
        map[lesson.planItemId] = _TopicProgress(
          id: lesson.planItemId,
          title: existing.title,
          position: existing.position,
          completed: true,
        );
      }
    }

    final List<_TopicProgress> topics = map.values.toList()
      ..sort((_TopicProgress a, _TopicProgress b) =>
          a.position.compareTo(b.position));

    return topics;
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final List<_TopicProgress> topics = _buildTopics();
    final int completed =
        topics.where((_TopicProgress topic) => topic.completed).length;
    final ColorScheme colors = Theme.of(context).colorScheme;

    if (topics.isEmpty) {
      return Padding(
        padding: const EdgeInsets.all(24),
        child: Text(
          l10n.learningNoTopics,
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
        Card(
          elevation: 0,
          color: colors.surfaceContainerLow,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  l10n.learningProgress('$completed', '${topics.length}'),
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w600),
                ),
                const SizedBox(height: 10),
                LinearProgressIndicator(
                  value: topics.isEmpty ? 0 : completed / topics.length,
                  minHeight: 8,
                  borderRadius: BorderRadius.circular(8),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        ...topics.map(
          (_TopicProgress topic) => Card(
            elevation: 0,
            color: colors.surfaceContainerLow,
            margin: const EdgeInsets.only(bottom: 8),
            child: ListTile(
              leading: Icon(
                topic.completed
                    ? Icons.check_circle
                    : Icons.radio_button_unchecked,
                color: topic.completed ? colors.primary : colors.outline,
              ),
              title: Text('${topic.position}. ${topic.title}'),
              subtitle: Text(topic.completed
                  ? l10n.learningTopicCompleted
                  : l10n.learningTopicUpcoming),
            ),
          ),
        ),
      ],
    );
  }
}
