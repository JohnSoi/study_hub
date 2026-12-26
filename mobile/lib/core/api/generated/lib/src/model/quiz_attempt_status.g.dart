// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_attempt_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const QuizAttemptStatus _$inProgress = const QuizAttemptStatus._('inProgress');
const QuizAttemptStatus _$completed = const QuizAttemptStatus._('completed');
const QuizAttemptStatus _$expired = const QuizAttemptStatus._('expired');

QuizAttemptStatus _$valueOf(String name) {
  switch (name) {
    case 'inProgress':
      return _$inProgress;
    case 'completed':
      return _$completed;
    case 'expired':
      return _$expired;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<QuizAttemptStatus> _$values =
    BuiltSet<QuizAttemptStatus>(const <QuizAttemptStatus>[
  _$inProgress,
  _$completed,
  _$expired,
]);

class _$QuizAttemptStatusMeta {
  const _$QuizAttemptStatusMeta();
  QuizAttemptStatus get inProgress => _$inProgress;
  QuizAttemptStatus get completed => _$completed;
  QuizAttemptStatus get expired => _$expired;
  QuizAttemptStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<QuizAttemptStatus> get values => _$values;
}

mixin _$QuizAttemptStatusMixin {
  // ignore: non_constant_identifier_names
  _$QuizAttemptStatusMeta get QuizAttemptStatus =>
      const _$QuizAttemptStatusMeta();
}

Serializer<QuizAttemptStatus> _$quizAttemptStatusSerializer =
    _$QuizAttemptStatusSerializer();

class _$QuizAttemptStatusSerializer
    implements PrimitiveSerializer<QuizAttemptStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'inProgress': 'in_progress',
    'completed': 'completed',
    'expired': 'expired',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'in_progress': 'inProgress',
    'completed': 'completed',
    'expired': 'expired',
  };

  @override
  final Iterable<Type> types = const <Type>[QuizAttemptStatus];
  @override
  final String wireName = 'QuizAttemptStatus';

  @override
  Object serialize(Serializers serializers, QuizAttemptStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  QuizAttemptStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      QuizAttemptStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
