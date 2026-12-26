//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'quiz_status.g.dart';

class QuizStatus extends EnumClass {

  /// Статус теста.  Notes:     Только `published` тест доступен студентам в окне доступности.  Examples:     >>> QuizStatus.DRAFT.value     'draft'
  @BuiltValueEnumConst(wireName: r'draft')
  static const QuizStatus draft = _$draft;
  /// Статус теста.  Notes:     Только `published` тест доступен студентам в окне доступности.  Examples:     >>> QuizStatus.DRAFT.value     'draft'
  @BuiltValueEnumConst(wireName: r'published')
  static const QuizStatus published = _$published;
  /// Статус теста.  Notes:     Только `published` тест доступен студентам в окне доступности.  Examples:     >>> QuizStatus.DRAFT.value     'draft'
  @BuiltValueEnumConst(wireName: r'archived')
  static const QuizStatus archived = _$archived;

  static Serializer<QuizStatus> get serializer => _$quizStatusSerializer;

  const QuizStatus._(String name): super(name);

  static BuiltSet<QuizStatus> get values => _$values;
  static QuizStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class QuizStatusMixin = Object with _$QuizStatusMixin;

