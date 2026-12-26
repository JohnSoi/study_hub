//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'ledger_entry_type.g.dart';

class LedgerEntryType extends EnumClass {

  /// Тип записи журнала списаний абонемента.  Notes:     Журнал append-only; исправления создают компенсирующие записи.  Examples:     >>> LedgerEntryType.ATTENDANCE_CHARGE.value     'attendance_charge'
  @BuiltValueEnumConst(wireName: r'attendance_charge')
  static const LedgerEntryType attendanceCharge = _$attendanceCharge;
  /// Тип записи журнала списаний абонемента.  Notes:     Журнал append-only; исправления создают компенсирующие записи.  Examples:     >>> LedgerEntryType.ATTENDANCE_CHARGE.value     'attendance_charge'
  @BuiltValueEnumConst(wireName: r'refund')
  static const LedgerEntryType refund = _$refund;
  /// Тип записи журнала списаний абонемента.  Notes:     Журнал append-only; исправления создают компенсирующие записи.  Examples:     >>> LedgerEntryType.ATTENDANCE_CHARGE.value     'attendance_charge'
  @BuiltValueEnumConst(wireName: r'adjustment')
  static const LedgerEntryType adjustment = _$adjustment;
  /// Тип записи журнала списаний абонемента.  Notes:     Журнал append-only; исправления создают компенсирующие записи.  Examples:     >>> LedgerEntryType.ATTENDANCE_CHARGE.value     'attendance_charge'
  @BuiltValueEnumConst(wireName: r'transfer_out')
  static const LedgerEntryType transferOut = _$transferOut;

  static Serializer<LedgerEntryType> get serializer => _$ledgerEntryTypeSerializer;

  const LedgerEntryType._(String name): super(name);

  static BuiltSet<LedgerEntryType> get values => _$values;
  static LedgerEntryType valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class LedgerEntryTypeMixin = Object with _$LedgerEntryTypeMixin;

