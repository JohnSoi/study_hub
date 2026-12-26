// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'guardian_link_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const GuardianLinkStatus _$pending = const GuardianLinkStatus._('pending');
const GuardianLinkStatus _$active = const GuardianLinkStatus._('active');
const GuardianLinkStatus _$revoked = const GuardianLinkStatus._('revoked');

GuardianLinkStatus _$valueOf(String name) {
  switch (name) {
    case 'pending':
      return _$pending;
    case 'active':
      return _$active;
    case 'revoked':
      return _$revoked;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<GuardianLinkStatus> _$values =
    BuiltSet<GuardianLinkStatus>(const <GuardianLinkStatus>[
  _$pending,
  _$active,
  _$revoked,
]);

class _$GuardianLinkStatusMeta {
  const _$GuardianLinkStatusMeta();
  GuardianLinkStatus get pending => _$pending;
  GuardianLinkStatus get active => _$active;
  GuardianLinkStatus get revoked => _$revoked;
  GuardianLinkStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<GuardianLinkStatus> get values => _$values;
}

mixin _$GuardianLinkStatusMixin {
  // ignore: non_constant_identifier_names
  _$GuardianLinkStatusMeta get GuardianLinkStatus =>
      const _$GuardianLinkStatusMeta();
}

Serializer<GuardianLinkStatus> _$guardianLinkStatusSerializer =
    _$GuardianLinkStatusSerializer();

class _$GuardianLinkStatusSerializer
    implements PrimitiveSerializer<GuardianLinkStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'pending': 'pending',
    'active': 'active',
    'revoked': 'revoked',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'pending': 'pending',
    'active': 'active',
    'revoked': 'revoked',
  };

  @override
  final Iterable<Type> types = const <Type>[GuardianLinkStatus];
  @override
  final String wireName = 'GuardianLinkStatus';

  @override
  Object serialize(Serializers serializers, GuardianLinkStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  GuardianLinkStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      GuardianLinkStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
