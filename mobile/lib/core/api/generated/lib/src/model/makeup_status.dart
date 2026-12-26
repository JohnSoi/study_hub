//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'makeup_status.g.dart';

class MakeupStatus extends EnumClass {

  /// Статус записи на отработку пропущенного занятия.  Notes:     Отмена возможна не позднее `MAKEUP_CANCEL_HOURS` до занятия.  Examples:     >>> MakeupStatus.BOOKED.value     'booked'
  @BuiltValueEnumConst(wireName: r'booked')
  static const MakeupStatus booked = _$booked;
  /// Статус записи на отработку пропущенного занятия.  Notes:     Отмена возможна не позднее `MAKEUP_CANCEL_HOURS` до занятия.  Examples:     >>> MakeupStatus.BOOKED.value     'booked'
  @BuiltValueEnumConst(wireName: r'attended')
  static const MakeupStatus attended = _$attended;
  /// Статус записи на отработку пропущенного занятия.  Notes:     Отмена возможна не позднее `MAKEUP_CANCEL_HOURS` до занятия.  Examples:     >>> MakeupStatus.BOOKED.value     'booked'
  @BuiltValueEnumConst(wireName: r'missed')
  static const MakeupStatus missed = _$missed;
  /// Статус записи на отработку пропущенного занятия.  Notes:     Отмена возможна не позднее `MAKEUP_CANCEL_HOURS` до занятия.  Examples:     >>> MakeupStatus.BOOKED.value     'booked'
  @BuiltValueEnumConst(wireName: r'cancelled')
  static const MakeupStatus cancelled = _$cancelled;

  static Serializer<MakeupStatus> get serializer => _$makeupStatusSerializer;

  const MakeupStatus._(String name): super(name);

  static BuiltSet<MakeupStatus> get values => _$values;
  static MakeupStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class MakeupStatusMixin = Object with _$MakeupStatusMixin;

