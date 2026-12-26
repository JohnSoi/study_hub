//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'lesson_status.g.dart';

class LessonStatus extends EnumClass {

  /// Статус занятия группы.  Notes:     Оплата преподавателя начисляется только за занятия в статусе `held`.  Examples:     >>> LessonStatus.HELD.value     'held'
  @BuiltValueEnumConst(wireName: r'planned')
  static const LessonStatus planned = _$planned;
  /// Статус занятия группы.  Notes:     Оплата преподавателя начисляется только за занятия в статусе `held`.  Examples:     >>> LessonStatus.HELD.value     'held'
  @BuiltValueEnumConst(wireName: r'held')
  static const LessonStatus held = _$held;
  /// Статус занятия группы.  Notes:     Оплата преподавателя начисляется только за занятия в статусе `held`.  Examples:     >>> LessonStatus.HELD.value     'held'
  @BuiltValueEnumConst(wireName: r'cancelled_by_school')
  static const LessonStatus cancelledBySchool = _$cancelledBySchool;
  /// Статус занятия группы.  Notes:     Оплата преподавателя начисляется только за занятия в статусе `held`.  Examples:     >>> LessonStatus.HELD.value     'held'
  @BuiltValueEnumConst(wireName: r'cancelled_by_teacher')
  static const LessonStatus cancelledByTeacher = _$cancelledByTeacher;

  static Serializer<LessonStatus> get serializer => _$lessonStatusSerializer;

  const LessonStatus._(String name): super(name);

  static BuiltSet<LessonStatus> get values => _$values;
  static LessonStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class LessonStatusMixin = Object with _$LessonStatusMixin;

