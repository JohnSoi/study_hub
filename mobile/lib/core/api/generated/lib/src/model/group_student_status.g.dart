// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'group_student_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const GroupStudentStatus _$active = const GroupStudentStatus._('active');
const GroupStudentStatus _$transferred =
    const GroupStudentStatus._('transferred');
const GroupStudentStatus _$completed = const GroupStudentStatus._('completed');
const GroupStudentStatus _$dropped = const GroupStudentStatus._('dropped');

GroupStudentStatus _$valueOf(String name) {
  switch (name) {
    case 'active':
      return _$active;
    case 'transferred':
      return _$transferred;
    case 'completed':
      return _$completed;
    case 'dropped':
      return _$dropped;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<GroupStudentStatus> _$values =
    BuiltSet<GroupStudentStatus>(const <GroupStudentStatus>[
  _$active,
  _$transferred,
  _$completed,
  _$dropped,
]);

class _$GroupStudentStatusMeta {
  const _$GroupStudentStatusMeta();
  GroupStudentStatus get active => _$active;
  GroupStudentStatus get transferred => _$transferred;
  GroupStudentStatus get completed => _$completed;
  GroupStudentStatus get dropped => _$dropped;
  GroupStudentStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<GroupStudentStatus> get values => _$values;
}

mixin _$GroupStudentStatusMixin {
  // ignore: non_constant_identifier_names
  _$GroupStudentStatusMeta get GroupStudentStatus =>
      const _$GroupStudentStatusMeta();
}

Serializer<GroupStudentStatus> _$groupStudentStatusSerializer =
    _$GroupStudentStatusSerializer();

class _$GroupStudentStatusSerializer
    implements PrimitiveSerializer<GroupStudentStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'active': 'active',
    'transferred': 'transferred',
    'completed': 'completed',
    'dropped': 'dropped',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'active': 'active',
    'transferred': 'transferred',
    'completed': 'completed',
    'dropped': 'dropped',
  };

  @override
  final Iterable<Type> types = const <Type>[GroupStudentStatus];
  @override
  final String wireName = 'GroupStudentStatus';

  @override
  Object serialize(Serializers serializers, GroupStudentStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  GroupStudentStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      GroupStudentStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
