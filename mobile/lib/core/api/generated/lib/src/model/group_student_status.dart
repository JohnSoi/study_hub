//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'group_student_status.g.dart';

class GroupStudentStatus extends EnumClass {

  /// Статус записи студента в группу.  Notes:     `transferred` используется при переводе в другой филиал или группу.  Examples:     >>> GroupStudentStatus.TRANSFERRED.value     'transferred'
  @BuiltValueEnumConst(wireName: r'active')
  static const GroupStudentStatus active = _$active;
  /// Статус записи студента в группу.  Notes:     `transferred` используется при переводе в другой филиал или группу.  Examples:     >>> GroupStudentStatus.TRANSFERRED.value     'transferred'
  @BuiltValueEnumConst(wireName: r'transferred')
  static const GroupStudentStatus transferred = _$transferred;
  /// Статус записи студента в группу.  Notes:     `transferred` используется при переводе в другой филиал или группу.  Examples:     >>> GroupStudentStatus.TRANSFERRED.value     'transferred'
  @BuiltValueEnumConst(wireName: r'completed')
  static const GroupStudentStatus completed = _$completed;
  /// Статус записи студента в группу.  Notes:     `transferred` используется при переводе в другой филиал или группу.  Examples:     >>> GroupStudentStatus.TRANSFERRED.value     'transferred'
  @BuiltValueEnumConst(wireName: r'dropped')
  static const GroupStudentStatus dropped = _$dropped;

  static Serializer<GroupStudentStatus> get serializer => _$groupStudentStatusSerializer;

  const GroupStudentStatus._(String name): super(name);

  static BuiltSet<GroupStudentStatus> get values => _$values;
  static GroupStudentStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class GroupStudentStatusMixin = Object with _$GroupStudentStatusMixin;

