/// Вкладка тестов группы и прохождения попытки студентом.
library;

import 'package:material_ui/material_ui.dart';
import 'package:studyhub_api/studyhub_api.dart' as generated;

import '../../../app/app_scope.dart';
import '../../../core/ui/async_content.dart';
import '../../../core/ui/formatters.dart';
import '../../../core/ui/model_labels.dart';
import '../../../l10n/app_localizations.dart';

/// Показывает опубликованные тесты и позволяет пройти попытку.
class QuizzesTab extends StatefulWidget {
  /// Создаёт вкладку тестов.
  const QuizzesTab({
    super.key,
    required this.quizzes,
    required this.localeCode,
    this.highlightedQuizId,
  });

  /// Тесты группы.
  final List<generated.QuizResponse> quizzes;

  /// Код языка форматирования дат.
  final String localeCode;

  /// UUID теста для визуальной подсветки (из push-перехода).
  final String? highlightedQuizId;

  @override
  State<QuizzesTab> createState() => _QuizzesTabState();
}

class _QuizzesTabState extends State<QuizzesTab> {
  generated.QuizAttemptStartResponse? _attempt;
  generated.QuizAttemptResultResponse? _result;
  final Map<String, dynamic> _answers = <String, dynamic>{};
  bool _submitting = false;
  Object? _error;
  String? _validationError;

  Future<void> _start(generated.QuizResponse quiz) async {
    final StudyHubScope scope = StudyHubScope.of(context);

    setState(() {
      _error = null;
      _validationError = null;
      _result = null;
    });

    try {
      final generated.QuizAttemptStartResponse attempt =
          await scope.services.learning.startQuizAttempt(quiz.id);

      if (!mounted) {
        return;
      }

      setState(() {
        _attempt = attempt;
        _answers.clear();

        for (final generated.QuizStudentQuestionResponse question
            in attempt.questions) {
          _answers[question.id] =
              questionTypeWire(question.type) == 'multiple_choice'
                  ? <String>[]
                  : '';
        }
      });
    } catch (error) {
      if (mounted) {
        setState(() {
          _error = error;
        });
      }
    }
  }

  Future<void> _submit() async {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final StudyHubScope scope = StudyHubScope.of(context);
    final generated.QuizAttemptStartResponse? attempt = _attempt;

    if (attempt == null) {
      return;
    }

    if (!_allAnswered(attempt)) {
      setState(() {
        _validationError = l10n.learningQuizAnswerRequired;
      });
      return;
    }

    setState(() {
      _submitting = true;
      _error = null;
      _validationError = null;
    });

    try {
      final generated.QuizAttemptResultResponse result =
          await scope.services.learning.submitQuizAttempt(
        attemptId: attempt.id,
        answers: Map<String, dynamic>.of(_answers),
      );

      if (!mounted) {
        return;
      }

      setState(() {
        _result = result;
        _attempt = null;
        _answers.clear();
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
          _submitting = false;
        });
      }
    }
  }

  bool _allAnswered(generated.QuizAttemptStartResponse attempt) {
    for (final generated.QuizStudentQuestionResponse question
        in attempt.questions) {
      final dynamic answer = _answers[question.id];
      final String type = questionTypeWire(question.type);

      if (type == 'multiple_choice') {
        if (answer is! List<String> || answer.isEmpty) {
          return false;
        }
      } else if (answer is! String || answer.trim().isEmpty) {
        return false;
      }
    }

    return true;
  }

  Widget _questionCard(
      generated.QuizStudentQuestionResponse question, AppLocalizations l10n) {
    final String type = questionTypeWire(question.type);

    return Card(
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 10),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              question.text,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 4),
            Text(
              l10n.learningQuizPoints('${question.points}'),
              style: Theme.of(context).textTheme.bodySmall,
            ),
            const SizedBox(height: 8),
            if (type == 'single_choice')
              ..._singleChoiceOptions(question, l10n)
            else if (type == 'multiple_choice')
              _multipleChoiceOptions(question)
            else
              TextFormField(
                key: Key('quiz-question-${question.id}'),
                initialValue: _answers[question.id] as String? ?? '',
                decoration: InputDecoration(
                  labelText: l10n.learningQuizAnswer,
                  border: const OutlineInputBorder(),
                ),
                onChanged: (String value) {
                  _answers[question.id] = value;
                },
              ),
          ],
        ),
      ),
    );
  }

  List<Widget> _singleChoiceOptions(
      generated.QuizStudentQuestionResponse question, AppLocalizations l10n) {
    final String selected =
        _answers[question.id] is String ? _answers[question.id] as String : '';

    return (question.options?.toList() ?? <String>[])
        .map(
          (String option) => ListTile(
            contentPadding: EdgeInsets.zero,
            leading: Icon(
              selected == option
                  ? Icons.radio_button_checked
                  : Icons.radio_button_unchecked,
            ),
            title: Text(option),
            onTap: () {
              setState(() {
                _answers[question.id] = option;
              });
            },
          ),
        )
        .toList();
  }

  Widget _multipleChoiceOptions(
      generated.QuizStudentQuestionResponse question) {
    final List<String> selected = _answers[question.id] is List<String>
        ? List<String>.of(_answers[question.id] as List<String>)
        : <String>[];

    return Column(
      children: (question.options?.toList() ?? <String>[])
          .map(
            (String option) => CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              value: selected.contains(option),
              title: Text(option),
              onChanged: (bool? checked) {
                setState(() {
                  if (checked == true) {
                    selected.add(option);
                  } else {
                    selected.remove(option);
                  }

                  _answers[question.id] = List<String>.of(selected);
                });
              },
            ),
          )
          .toList(),
    );
  }

  Widget _attemptView(
      AppLocalizations l10n, generated.QuizAttemptStartResponse attempt) {
    final ColorScheme colors = Theme.of(context).colorScheme;

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        ActionErrorBanner(error: _error),
        if (_validationError != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: InlineMessage(
              key: const Key('quiz-validation-error'),
              message: _validationError!,
            ),
          ),
        Card(
          elevation: 0,
          color: colors.surfaceContainerLow,
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  l10n.learningQuizAttemptTitle('${attempt.attemptNumber}'),
                  style: Theme.of(context)
                      .textTheme
                      .titleMedium
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 4),
                Text(
                  l10n.learningQuizExpires(
                      formatDateTime(attempt.expiresAt, widget.localeCode)),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
                const SizedBox(height: 8),
                OutlinedButton(
                  onPressed: _submitting
                      ? null
                      : () {
                          setState(() {
                            _attempt = null;
                            _answers.clear();
                            _validationError = null;
                          });
                        },
                  child: Text(l10n.cancel),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        ...attempt.questions.toList().asMap().entries.map(
              (MapEntry<int, generated.QuizStudentQuestionResponse> entry) =>
                  _indexedQuestion(
                entry.key + 1,
                entry.value,
                l10n,
              ),
            ),
        const SizedBox(height: 8),
        FilledButton.icon(
          key: const Key('quiz-submit'),
          onPressed: _submitting ? null : _submit,
          icon: _submitting
              ? const SizedBox(
                  width: 16,
                  height: 16,
                  child: CircularProgressIndicator(strokeWidth: 2),
                )
              : const Icon(Icons.task_alt),
          label: Text(l10n.learningQuizSubmit),
        ),
      ],
    );
  }

  Widget _indexedQuestion(int number,
      generated.QuizStudentQuestionResponse question, AppLocalizations l10n) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '$number.',
          style: Theme.of(context).textTheme.labelLarge,
        ),
        _questionCard(question, l10n),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final AppLocalizations l10n = AppLocalizations.of(context);
    final ColorScheme colors = Theme.of(context).colorScheme;
    final generated.QuizAttemptStartResponse? attempt = _attempt;

    if (attempt != null) {
      return _attemptView(l10n, attempt);
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        ActionErrorBanner(error: _error),
        if (_result != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: InlineMessage(
              key: const Key('quiz-result'),
              isError: false,
              message: l10n.learningQuizResult(
                '${_result!.scorePercent ?? 0}',
                _result!.passed == true
                    ? l10n.learningQuizPassed
                    : l10n.learningQuizFailed,
              ),
            ),
          ),
        if (widget.quizzes.isEmpty)
          Text(
            l10n.learningNoQuizzes,
            style: Theme.of(context)
                .textTheme
                .bodyMedium
                ?.copyWith(color: colors.onSurfaceVariant),
          )
        else
          ...widget.quizzes.map((generated.QuizResponse quiz) {
            final bool highlighted = widget.highlightedQuizId == quiz.id;
            final List<String> params = <String>[
              l10n.learningQuizAttempts('${quiz.maxAttempts}'),
              l10n.learningQuizPassing('${quiz.passingScore}'),
              if (quiz.timeLimitMinutes != null)
                l10n.learningQuizTimeLimit('${quiz.timeLimitMinutes}'),
            ];

            return Card(
              key: Key('quiz-card-${quiz.id}'),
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
                      quiz.title,
                      style: Theme.of(context)
                          .textTheme
                          .titleMedium
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                    if (quiz.description != null &&
                        quiz.description!.isNotEmpty) ...[
                      const SizedBox(height: 6),
                      Text(quiz.description!),
                    ],
                    const SizedBox(height: 6),
                    Text(
                      params.join(' · '),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                    const SizedBox(height: 10),
                    FilledButton.tonalIcon(
                      key: Key('quiz-start-${quiz.id}'),
                      onPressed: _submitting ? null : () => _start(quiz),
                      icon: const Icon(Icons.play_arrow_outlined),
                      label: Text(l10n.learningQuizStart),
                    ),
                  ],
                ),
              ),
            );
          }),
      ],
    );
  }
}
