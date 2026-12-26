// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'ledger_entry_type.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const LedgerEntryType _$attendanceCharge =
    const LedgerEntryType._('attendanceCharge');
const LedgerEntryType _$refund = const LedgerEntryType._('refund');
const LedgerEntryType _$adjustment = const LedgerEntryType._('adjustment');
const LedgerEntryType _$transferOut = const LedgerEntryType._('transferOut');

LedgerEntryType _$valueOf(String name) {
  switch (name) {
    case 'attendanceCharge':
      return _$attendanceCharge;
    case 'refund':
      return _$refund;
    case 'adjustment':
      return _$adjustment;
    case 'transferOut':
      return _$transferOut;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<LedgerEntryType> _$values =
    BuiltSet<LedgerEntryType>(const <LedgerEntryType>[
  _$attendanceCharge,
  _$refund,
  _$adjustment,
  _$transferOut,
]);

class _$LedgerEntryTypeMeta {
  const _$LedgerEntryTypeMeta();
  LedgerEntryType get attendanceCharge => _$attendanceCharge;
  LedgerEntryType get refund => _$refund;
  LedgerEntryType get adjustment => _$adjustment;
  LedgerEntryType get transferOut => _$transferOut;
  LedgerEntryType valueOf(String name) => _$valueOf(name);
  BuiltSet<LedgerEntryType> get values => _$values;
}

mixin _$LedgerEntryTypeMixin {
  // ignore: non_constant_identifier_names
  _$LedgerEntryTypeMeta get LedgerEntryType => const _$LedgerEntryTypeMeta();
}

Serializer<LedgerEntryType> _$ledgerEntryTypeSerializer =
    _$LedgerEntryTypeSerializer();

class _$LedgerEntryTypeSerializer
    implements PrimitiveSerializer<LedgerEntryType> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'attendanceCharge': 'attendance_charge',
    'refund': 'refund',
    'adjustment': 'adjustment',
    'transferOut': 'transfer_out',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'attendance_charge': 'attendanceCharge',
    'refund': 'refund',
    'adjustment': 'adjustment',
    'transfer_out': 'transferOut',
  };

  @override
  final Iterable<Type> types = const <Type>[LedgerEntryType];
  @override
  final String wireName = 'LedgerEntryType';

  @override
  Object serialize(Serializers serializers, LedgerEntryType object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  LedgerEntryType deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      LedgerEntryType.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
