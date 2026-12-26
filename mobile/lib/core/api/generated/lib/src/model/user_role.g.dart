// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'user_role.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const UserRole _$student = const UserRole._('student');
const UserRole _$teacher = const UserRole._('teacher');
const UserRole _$admin = const UserRole._('admin');
const UserRole _$parent = const UserRole._('parent');
const UserRole _$director = const UserRole._('director');
const UserRole _$academicHead = const UserRole._('academicHead');
const UserRole _$manager = const UserRole._('manager');

UserRole _$valueOf(String name) {
  switch (name) {
    case 'student':
      return _$student;
    case 'teacher':
      return _$teacher;
    case 'admin':
      return _$admin;
    case 'parent':
      return _$parent;
    case 'director':
      return _$director;
    case 'academicHead':
      return _$academicHead;
    case 'manager':
      return _$manager;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<UserRole> _$values = BuiltSet<UserRole>(const <UserRole>[
  _$student,
  _$teacher,
  _$admin,
  _$parent,
  _$director,
  _$academicHead,
  _$manager,
]);

class _$UserRoleMeta {
  const _$UserRoleMeta();
  UserRole get student => _$student;
  UserRole get teacher => _$teacher;
  UserRole get admin => _$admin;
  UserRole get parent => _$parent;
  UserRole get director => _$director;
  UserRole get academicHead => _$academicHead;
  UserRole get manager => _$manager;
  UserRole valueOf(String name) => _$valueOf(name);
  BuiltSet<UserRole> get values => _$values;
}

mixin _$UserRoleMixin {
  // ignore: non_constant_identifier_names
  _$UserRoleMeta get UserRole => const _$UserRoleMeta();
}

Serializer<UserRole> _$userRoleSerializer = _$UserRoleSerializer();

class _$UserRoleSerializer implements PrimitiveSerializer<UserRole> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'student': 'student',
    'teacher': 'teacher',
    'admin': 'admin',
    'parent': 'parent',
    'director': 'director',
    'academicHead': 'academic_head',
    'manager': 'manager',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'student': 'student',
    'teacher': 'teacher',
    'admin': 'admin',
    'parent': 'parent',
    'director': 'director',
    'academic_head': 'academicHead',
    'manager': 'manager',
  };

  @override
  final Iterable<Type> types = const <Type>[UserRole];
  @override
  final String wireName = 'UserRole';

  @override
  Object serialize(Serializers serializers, UserRole object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  UserRole deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      UserRole.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
