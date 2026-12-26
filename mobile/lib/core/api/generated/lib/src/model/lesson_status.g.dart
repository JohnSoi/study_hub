// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'lesson_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const LessonStatus _$planned = const LessonStatus._('planned');
const LessonStatus _$held = const LessonStatus._('held');
const LessonStatus _$cancelledBySchool =
    const LessonStatus._('cancelledBySchool');
const LessonStatus _$cancelledByTeacher =
    const LessonStatus._('cancelledByTeacher');

LessonStatus _$valueOf(String name) {
  switch (name) {
    case 'planned':
      return _$planned;
    case 'held':
      return _$held;
    case 'cancelledBySchool':
      return _$cancelledBySchool;
    case 'cancelledByTeacher':
      return _$cancelledByTeacher;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<LessonStatus> _$values =
    BuiltSet<LessonStatus>(const <LessonStatus>[
  _$planned,
  _$held,
  _$cancelledBySchool,
  _$cancelledByTeacher,
]);

class _$LessonStatusMeta {
  const _$LessonStatusMeta();
  LessonStatus get planned => _$planned;
  LessonStatus get held => _$held;
  LessonStatus get cancelledBySchool => _$cancelledBySchool;
  LessonStatus get cancelledByTeacher => _$cancelledByTeacher;
  LessonStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<LessonStatus> get values => _$values;
}

mixin _$LessonStatusMixin {
  // ignore: non_constant_identifier_names
  _$LessonStatusMeta get LessonStatus => const _$LessonStatusMeta();
}

Serializer<LessonStatus> _$lessonStatusSerializer = _$LessonStatusSerializer();

class _$LessonStatusSerializer implements PrimitiveSerializer<LessonStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'planned': 'planned',
    'held': 'held',
    'cancelledBySchool': 'cancelled_by_school',
    'cancelledByTeacher': 'cancelled_by_teacher',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'planned': 'planned',
    'held': 'held',
    'cancelled_by_school': 'cancelledBySchool',
    'cancelled_by_teacher': 'cancelledByTeacher',
  };

  @override
  final Iterable<Type> types = const <Type>[LessonStatus];
  @override
  final String wireName = 'LessonStatus';

  @override
  Object serialize(Serializers serializers, LessonStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  LessonStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      LessonStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
