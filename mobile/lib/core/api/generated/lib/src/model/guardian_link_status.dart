//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'guardian_link_status.g.dart';

class GuardianLinkStatus extends EnumClass {

  /// Статус связи «родитель/куратор — студент».  Notes:     Связь подтверждается студентом и отзывается любой стороной.  Examples:     >>> GuardianLinkStatus.ACTIVE.value     'active'
  @BuiltValueEnumConst(wireName: r'pending')
  static const GuardianLinkStatus pending = _$pending;
  /// Статус связи «родитель/куратор — студент».  Notes:     Связь подтверждается студентом и отзывается любой стороной.  Examples:     >>> GuardianLinkStatus.ACTIVE.value     'active'
  @BuiltValueEnumConst(wireName: r'active')
  static const GuardianLinkStatus active = _$active;
  /// Статус связи «родитель/куратор — студент».  Notes:     Связь подтверждается студентом и отзывается любой стороной.  Examples:     >>> GuardianLinkStatus.ACTIVE.value     'active'
  @BuiltValueEnumConst(wireName: r'revoked')
  static const GuardianLinkStatus revoked = _$revoked;

  static Serializer<GuardianLinkStatus> get serializer => _$guardianLinkStatusSerializer;

  const GuardianLinkStatus._(String name): super(name);

  static BuiltSet<GuardianLinkStatus> get values => _$values;
  static GuardianLinkStatus valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class GuardianLinkStatusMixin = Object with _$GuardianLinkStatusMixin;

