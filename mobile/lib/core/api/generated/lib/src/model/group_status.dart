//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'group_status.g.dart';

class GroupStatus extends EnumClass {

  /// Статус учебной группы.  Notes:     Переходы статусов описаны в §7.1 спецификации.  Examples:     >>> GroupStatus.RECRUITING.value     'recruiting'
  @BuiltValueEnumConst(wireName: r'draft')
  static const GroupStatus draft = _$draft;
  /// Статус учебной группы.  Notes:     Переходы статусов описаны в §7.1 спецификации.  Examples:     >>> GroupStatus.RECRUITING.value     'recruiting'
  @BuiltValueEnumConst(wireName: r'recruiting')
  static const GroupStatus recruiting = _$recruiting;
  /// Статус учебной группы.  Notes:     Переходы статусов описаны в §7.1 спецификации.  Examples:     >>> GroupStatus.RECRUITING.value     'recruiting'
  @BuiltValueEnumConst(wireName: r'active')
  static const GroupStatus active = _$active;
  /// Статус учебной группы.  Notes:     Переходы статусов описаны в §7.1 спецификации.  Examples:     >>> GroupStatus.RECRUITING.value     'recruiting'
  @BuiltValueEnumConst(wireName: r'finished')
  static const GroupStatus finished = _$finished;
  /// Статус учебной группы.  Notes:     Переходы статусов описаны в §7.1 спецификации.  Examples:     >>> GroupStatus.RECRUITING.value     'recruiting'
  @BuiltValueEnumConst(wireName: r'cancelled')
  static const GroupStatus cancelled = _$cancelled;

  static Serializer<GroupStatus> get serializer => _$groupStatusSerializer;

  const GroupStatus._(String name): super(name);

  static BuiltSet<GroupStatus> get values => _$values;
  static GroupStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class GroupStatusMixin = Object with _$GroupStatusMixin;

