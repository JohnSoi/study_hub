// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attendance_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const AttendanceStatus _$present = const AttendanceStatus._('present');
const AttendanceStatus _$late_ = const AttendanceStatus._('late_');
const AttendanceStatus _$absent = const AttendanceStatus._('absent');
const AttendanceStatus _$excused = const AttendanceStatus._('excused');
const AttendanceStatus _$makeupAttended =
    const AttendanceStatus._('makeupAttended');

AttendanceStatus _$valueOf(String name) {
  switch (name) {
    case 'present':
      return _$present;
    case 'late_':
      return _$late_;
    case 'absent':
      return _$absent;
    case 'excused':
      return _$excused;
    case 'makeupAttended':
      return _$makeupAttended;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<AttendanceStatus> _$values =
    BuiltSet<AttendanceStatus>(const <AttendanceStatus>[
  _$present,
  _$late_,
  _$absent,
  _$excused,
  _$makeupAttended,
]);

class _$AttendanceStatusMeta {
  const _$AttendanceStatusMeta();
  AttendanceStatus get present => _$present;
  AttendanceStatus get late_ => _$late_;
  AttendanceStatus get absent => _$absent;
  AttendanceStatus get excused => _$excused;
  AttendanceStatus get makeupAttended => _$makeupAttended;
  AttendanceStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<AttendanceStatus> get values => _$values;
}

mixin _$AttendanceStatusMixin {
  // ignore: non_constant_identifier_names
  _$AttendanceStatusMeta get AttendanceStatus => const _$AttendanceStatusMeta();
}

Serializer<AttendanceStatus> _$attendanceStatusSerializer =
    _$AttendanceStatusSerializer();

class _$AttendanceStatusSerializer
    implements PrimitiveSerializer<AttendanceStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'present': 'present',
    'late_': 'late',
    'absent': 'absent',
    'excused': 'excused',
    'makeupAttended': 'makeup_attended',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'present': 'present',
    'late': 'late_',
    'absent': 'absent',
    'excused': 'excused',
    'makeup_attended': 'makeupAttended',
  };

  @override
  final Iterable<Type> types = const <Type>[AttendanceStatus];
  @override
  final String wireName = 'AttendanceStatus';

  @override
  Object serialize(Serializers serializers, AttendanceStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  AttendanceStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      AttendanceStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
