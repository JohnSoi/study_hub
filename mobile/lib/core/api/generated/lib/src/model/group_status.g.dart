// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'group_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const GroupStatus _$draft = const GroupStatus._('draft');
const GroupStatus _$recruiting = const GroupStatus._('recruiting');
const GroupStatus _$active = const GroupStatus._('active');
const GroupStatus _$finished = const GroupStatus._('finished');
const GroupStatus _$cancelled = const GroupStatus._('cancelled');

GroupStatus _$valueOf(String name) {
  switch (name) {
    case 'draft':
      return _$draft;
    case 'recruiting':
      return _$recruiting;
    case 'active':
      return _$active;
    case 'finished':
      return _$finished;
    case 'cancelled':
      return _$cancelled;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<GroupStatus> _$values =
    BuiltSet<GroupStatus>(const <GroupStatus>[
  _$draft,
  _$recruiting,
  _$active,
  _$finished,
  _$cancelled,
]);

class _$GroupStatusMeta {
  const _$GroupStatusMeta();
  GroupStatus get draft => _$draft;
  GroupStatus get recruiting => _$recruiting;
  GroupStatus get active => _$active;
  GroupStatus get finished => _$finished;
  GroupStatus get cancelled => _$cancelled;
  GroupStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<GroupStatus> get values => _$values;
}

mixin _$GroupStatusMixin {
  // ignore: non_constant_identifier_names
  _$GroupStatusMeta get GroupStatus => const _$GroupStatusMeta();
}

Serializer<GroupStatus> _$groupStatusSerializer = _$GroupStatusSerializer();

class _$GroupStatusSerializer implements PrimitiveSerializer<GroupStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'draft': 'draft',
    'recruiting': 'recruiting',
    'active': 'active',
    'finished': 'finished',
    'cancelled': 'cancelled',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'draft': 'draft',
    'recruiting': 'recruiting',
    'active': 'active',
    'finished': 'finished',
    'cancelled': 'cancelled',
  };

  @override
  final Iterable<Type> types = const <Type>[GroupStatus];
  @override
  final String wireName = 'GroupStatus';

  @override
  Object serialize(Serializers serializers, GroupStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  GroupStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      GroupStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
