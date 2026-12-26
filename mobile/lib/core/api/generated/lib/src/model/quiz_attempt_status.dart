//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_attempt_status.g.dart';

class QuizAttemptStatus extends EnumClass {

  /// Статус попытки прохождения теста.  Notes:     Таймер ограничивается сервером через `expires_at`.  Examples:     >>> QuizAttemptStatus.IN_PROGRESS.value     'in_progress'
  @BuiltValueEnumConst(wireName: r'in_progress')
  static const QuizAttemptStatus inProgress = _$inProgress;
  /// Статус попытки прохождения теста.  Notes:     Таймер ограничивается сервером через `expires_at`.  Examples:     >>> QuizAttemptStatus.IN_PROGRESS.value     'in_progress'
  @BuiltValueEnumConst(wireName: r'completed')
  static const QuizAttemptStatus completed = _$completed;
  /// Статус попытки прохождения теста.  Notes:     Таймер ограничивается сервером через `expires_at`.  Examples:     >>> QuizAttemptStatus.IN_PROGRESS.value     'in_progress'
  @BuiltValueEnumConst(wireName: r'expired')
  static const QuizAttemptStatus expired = _$expired;

  static Serializer<QuizAttemptStatus> get serializer => _$quizAttemptStatusSerializer;

  const QuizAttemptStatus._(String name): super(name);

  static BuiltSet<QuizAttemptStatus> get values => _$values;
  static QuizAttemptStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class QuizAttemptStatusMixin = Object with _$QuizAttemptStatusMixin;

