// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'invoice_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const InvoiceStatus _$unpaid = const InvoiceStatus._('unpaid');
const InvoiceStatus _$paid = const InvoiceStatus._('paid');
const InvoiceStatus _$cancelled = const InvoiceStatus._('cancelled');
const InvoiceStatus _$refunded = const InvoiceStatus._('refunded');

InvoiceStatus _$valueOf(String name) {
  switch (name) {
    case 'unpaid':
      return _$unpaid;
    case 'paid':
      return _$paid;
    case 'cancelled':
      return _$cancelled;
    case 'refunded':
      return _$refunded;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<InvoiceStatus> _$values =
    BuiltSet<InvoiceStatus>(const <InvoiceStatus>[
  _$unpaid,
  _$paid,
  _$cancelled,
  _$refunded,
]);

class _$InvoiceStatusMeta {
  const _$InvoiceStatusMeta();
  InvoiceStatus get unpaid => _$unpaid;
  InvoiceStatus get paid => _$paid;
  InvoiceStatus get cancelled => _$cancelled;
  InvoiceStatus get refunded => _$refunded;
  InvoiceStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<InvoiceStatus> get values => _$values;
}

mixin _$InvoiceStatusMixin {
  // ignore: non_constant_identifier_names
  _$InvoiceStatusMeta get InvoiceStatus => const _$InvoiceStatusMeta();
}

Serializer<InvoiceStatus> _$invoiceStatusSerializer =
    _$InvoiceStatusSerializer();

class _$InvoiceStatusSerializer implements PrimitiveSerializer<InvoiceStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'unpaid': 'unpaid',
    'paid': 'paid',
    'cancelled': 'cancelled',
    'refunded': 'refunded',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'unpaid': 'unpaid',
    'paid': 'paid',
    'cancelled': 'cancelled',
    'refunded': 'refunded',
  };

  @override
  final Iterable<Type> types = const <Type>[InvoiceStatus];
  @override
  final String wireName = 'InvoiceStatus';

  @override
  Object serialize(Serializers serializers, InvoiceStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  InvoiceStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      InvoiceStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
