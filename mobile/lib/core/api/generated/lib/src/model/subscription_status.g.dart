// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'subscription_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const SubscriptionStatus _$active = const SubscriptionStatus._('active');
const SubscriptionStatus _$exhausted = const SubscriptionStatus._('exhausted');
const SubscriptionStatus _$expired = const SubscriptionStatus._('expired');
const SubscriptionStatus _$cancelled = const SubscriptionStatus._('cancelled');

SubscriptionStatus _$valueOf(String name) {
  switch (name) {
    case 'active':
      return _$active;
    case 'exhausted':
      return _$exhausted;
    case 'expired':
      return _$expired;
    case 'cancelled':
      return _$cancelled;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<SubscriptionStatus> _$values =
    BuiltSet<SubscriptionStatus>(const <SubscriptionStatus>[
  _$active,
  _$exhausted,
  _$expired,
  _$cancelled,
]);

class _$SubscriptionStatusMeta {
  const _$SubscriptionStatusMeta();
  SubscriptionStatus get active => _$active;
  SubscriptionStatus get exhausted => _$exhausted;
  SubscriptionStatus get expired => _$expired;
  SubscriptionStatus get cancelled => _$cancelled;
  SubscriptionStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<SubscriptionStatus> get values => _$values;
}

mixin _$SubscriptionStatusMixin {
  // ignore: non_constant_identifier_names
  _$SubscriptionStatusMeta get SubscriptionStatus =>
      const _$SubscriptionStatusMeta();
}

Serializer<SubscriptionStatus> _$subscriptionStatusSerializer =
    _$SubscriptionStatusSerializer();

class _$SubscriptionStatusSerializer
    implements PrimitiveSerializer<SubscriptionStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'active': 'active',
    'exhausted': 'exhausted',
    'expired': 'expired',
    'cancelled': 'cancelled',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'active': 'active',
    'exhausted': 'exhausted',
    'expired': 'expired',
    'cancelled': 'cancelled',
  };

  @override
  final Iterable<Type> types = const <Type>[SubscriptionStatus];
  @override
  final String wireName = 'SubscriptionStatus';

  @override
  Object serialize(Serializers serializers, SubscriptionStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  SubscriptionStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      SubscriptionStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
