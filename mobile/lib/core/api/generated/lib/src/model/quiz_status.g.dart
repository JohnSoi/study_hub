// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'quiz_status.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const QuizStatus _$draft = const QuizStatus._('draft');
const QuizStatus _$published = const QuizStatus._('published');
const QuizStatus _$archived = const QuizStatus._('archived');

QuizStatus _$valueOf(String name) {
  switch (name) {
    case 'draft':
      return _$draft;
    case 'published':
      return _$published;
    case 'archived':
      return _$archived;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<QuizStatus> _$values = BuiltSet<QuizStatus>(const <QuizStatus>[
  _$draft,
  _$published,
  _$archived,
]);

class _$QuizStatusMeta {
  const _$QuizStatusMeta();
  QuizStatus get draft => _$draft;
  QuizStatus get published => _$published;
  QuizStatus get archived => _$archived;
  QuizStatus valueOf(String name) => _$valueOf(name);
  BuiltSet<QuizStatus> get values => _$values;
}

mixin _$QuizStatusMixin {
  // ignore: non_constant_identifier_names
  _$QuizStatusMeta get QuizStatus => const _$QuizStatusMeta();
}

Serializer<QuizStatus> _$quizStatusSerializer = _$QuizStatusSerializer();

class _$QuizStatusSerializer implements PrimitiveSerializer<QuizStatus> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'draft': 'draft',
    'published': 'published',
    'archived': 'archived',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'draft': 'draft',
    'published': 'published',
    'archived': 'archived',
  };

  @override
  final Iterable<Type> types = const <Type>[QuizStatus];
  @override
  final String wireName = 'QuizStatus';

  @override
  Object serialize(Serializers serializers, QuizStatus object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  QuizStatus deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      QuizStatus.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
