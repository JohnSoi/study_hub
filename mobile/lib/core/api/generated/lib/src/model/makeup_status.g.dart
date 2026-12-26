// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'makeup_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const MakeupStatus _$booked = const MakeupStatus._('booked');
const MakeupStatus _$attended = const MakeupStatus._('attended');
const MakeupStatus _$missed = const MakeupStatus._('missed');
const MakeupStatus _$cancelled = const MakeupStatus._('cancelled');

MakeupStatus _$valueOf(String name) {
  switch (name) {
    case 'booked':
      return _$booked;
    case 'attended':
      return _$attended;
    case 'missed':
      return _$missed;
    case 'cancelled':
      return _$cancelled;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<MakeupStatus> _$values =
    BuiltSet<MakeupStatus>(const <MakeupStatus>[
  _$booked,
  _$attended,
  _$missed,
  _$cancelled,
]);

class _$MakeupStatusMeta {
  const _$MakeupStatusMeta();
  MakeupStatus get booked => _$booked;
  MakeupStatus get attended => _$attended;
  MakeupStatus get missed => _$missed;
  MakeupStatus get cancelled => _$cancelled;
  MakeupStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<MakeupStatus> get values => _$values;
}

mixin _$MakeupStatusMixin {
  // ignore: non_constant_identifier_names
  _$MakeupStatusMeta get MakeupStatus => const _$MakeupStatusMeta();
}

Serializer<MakeupStatus> _$makeupStatusSerializer = _$MakeupStatusSerializer();

class _$MakeupStatusSerializer implements PrimitiveSerializer<MakeupStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'booked': 'booked',
    'attended': 'attended',
    'missed': 'missed',
    'cancelled': 'cancelled',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'booked': 'booked',
    'attended': 'attended',
    'missed': 'missed',
    'cancelled': 'cancelled',
  };

  @override
  final Iterable<Type> types = const <Type>[MakeupStatus];
  @override
  final String wireName = 'MakeupStatus';

  @override
  Object serialize(Serializers serializers, MakeupStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  MakeupStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      MakeupStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
