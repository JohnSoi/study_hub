//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'submission_status.g.dart';

class SubmissionStatus extends EnumClass {

  /// Статус сдачи задания студентом.  Notes:     Повторная сдача до оценивания перезаписывает прежнюю; после оценки запрещена.  Examples:     >>> SubmissionStatus.GRADED.value     'graded'
  @BuiltValueEnumConst(wireName: r'submitted')
  static const SubmissionStatus submitted = _$submitted;
  /// Статус сдачи задания студентом.  Notes:     Повторная сдача до оценивания перезаписывает прежнюю; после оценки запрещена.  Examples:     >>> SubmissionStatus.GRADED.value     'graded'
  @BuiltValueEnumConst(wireName: r'graded')
  static const SubmissionStatus graded = _$graded;

  static Serializer<SubmissionStatus> get serializer => _$submissionStatusSerializer;

  const SubmissionStatus._(String name): super(name);

  static BuiltSet<SubmissionStatus> get values => _$values;
  static SubmissionStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class SubmissionStatusMixin = Object with _$SubmissionStatusMixin;

