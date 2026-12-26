// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'submission_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const SubmissionStatus _$submitted = const SubmissionStatus._('submitted');
const SubmissionStatus _$graded = const SubmissionStatus._('graded');

SubmissionStatus _$valueOf(String name) {
  switch (name) {
    case 'submitted':
      return _$submitted;
    case 'graded':
      return _$graded;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<SubmissionStatus> _$values =
    BuiltSet<SubmissionStatus>(const <SubmissionStatus>[
  _$submitted,
  _$graded,
]);

class _$SubmissionStatusMeta {
  const _$SubmissionStatusMeta();
  SubmissionStatus get submitted => _$submitted;
  SubmissionStatus get graded => _$graded;
  SubmissionStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<SubmissionStatus> get values => _$values;
}

mixin _$SubmissionStatusMixin {
  // ignore: non_constant_identifier_names
  _$SubmissionStatusMeta get SubmissionStatus => const _$SubmissionStatusMeta();
}

Serializer<SubmissionStatus> _$submissionStatusSerializer =
    _$SubmissionStatusSerializer();

class _$SubmissionStatusSerializer
    implements PrimitiveSerializer<SubmissionStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'submitted': 'submitted',
    'graded': 'graded',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'submitted': 'submitted',
    'graded': 'graded',
  };

  @override
  final Iterable<Type> types = const <Type>[SubmissionStatus];
  @override
  final String wireName = 'SubmissionStatus';

  @override
  Object serialize(Serializers serializers, SubmissionStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  SubmissionStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      SubmissionStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
