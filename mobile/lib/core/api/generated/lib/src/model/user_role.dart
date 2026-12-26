//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'user_role.g.dart';

class UserRole extends EnumClass {

  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'student')
  static const UserRole student = _$student;
  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'teacher')
  static const UserRole teacher = _$teacher;
  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'admin')
  static const UserRole admin = _$admin;
  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'parent')
  static const UserRole parent = _$parent;
  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'director')
  static const UserRole director = _$director;
  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'academic_head')
  static const UserRole academicHead = _$academicHead;
  /// Основная роль пользователя StudyHub.  Notes:     У пользователя одна основная роль; совмещение выражается назначениями.  Examples:     >>> UserRole.STUDENT.value     'student'
  @BuiltValueEnumConst(wireName: r'manager')
  static const UserRole manager = _$manager;

  static Serializer<UserRole> get serializer => _$userRoleSerializer;

  const UserRole._(String name): super(name);

  static BuiltSet<UserRole> get values => _$values;
  static UserRole valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class UserRoleMixin = Object with _$UserRoleMixin;

