//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'attendance_status.g.dart';

class AttendanceStatus extends EnumClass {

  /// Статус посещаемости студента на занятии.  Notes:     `present`, `late` и `absent` списывают занятие с абонемента;     `excused` и `makeup_attended` не списывают.  Examples:     >>> AttendanceStatus.EXCUSED.value     'excused'
  @BuiltValueEnumConst(wireName: r'present')
  static const AttendanceStatus present = _$present;
  /// Статус посещаемости студента на занятии.  Notes:     `present`, `late` и `absent` списывают занятие с абонемента;     `excused` и `makeup_attended` не списывают.  Examples:     >>> AttendanceStatus.EXCUSED.value     'excused'
  @BuiltValueEnumConst(wireName: r'late')
  static const AttendanceStatus late_ = _$late_;
  /// Статус посещаемости студента на занятии.  Notes:     `present`, `late` и `absent` списывают занятие с абонемента;     `excused` и `makeup_attended` не списывают.  Examples:     >>> AttendanceStatus.EXCUSED.value     'excused'
  @BuiltValueEnumConst(wireName: r'absent')
  static const AttendanceStatus absent = _$absent;
  /// Статус посещаемости студента на занятии.  Notes:     `present`, `late` и `absent` списывают занятие с абонемента;     `excused` и `makeup_attended` не списывают.  Examples:     >>> AttendanceStatus.EXCUSED.value     'excused'
  @BuiltValueEnumConst(wireName: r'excused')
  static const AttendanceStatus excused = _$excused;
  /// Статус посещаемости студента на занятии.  Notes:     `present`, `late` и `absent` списывают занятие с абонемента;     `excused` и `makeup_attended` не списывают.  Examples:     >>> AttendanceStatus.EXCUSED.value     'excused'
  @BuiltValueEnumConst(wireName: r'makeup_attended')
  static const AttendanceStatus makeupAttended = _$makeupAttended;

  static Serializer<AttendanceStatus> get serializer => _$attendanceStatusSerializer;

  const AttendanceStatus._(String name): super(name);

  static BuiltSet<AttendanceStatus> get values => _$values;
  static AttendanceStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class AttendanceStatusMixin = Object with _$AttendanceStatusMixin;

