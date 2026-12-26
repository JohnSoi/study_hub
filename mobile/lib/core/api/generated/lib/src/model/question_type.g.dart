// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'question_type.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const QuestionType _$singleChoice = const QuestionType._('singleChoice');
const QuestionType _$multipleChoice = const QuestionType._('multipleChoice');
const QuestionType _$shortText = const QuestionType._('shortText');

QuestionType _$valueOf(String name) {
  switch (name) {
    case 'singleChoice':
      return _$singleChoice;
    case 'multipleChoice':
      return _$multipleChoice;
    case 'shortText':
      return _$shortText;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<QuestionType> _$values =
    BuiltSet<QuestionType>(const <QuestionType>[
  _$singleChoice,
  _$multipleChoice,
  _$shortText,
]);

class _$QuestionTypeMeta {
  const _$QuestionTypeMeta();
  QuestionType get singleChoice => _$singleChoice;
  QuestionType get multipleChoice => _$multipleChoice;
  QuestionType get shortText => _$shortText;
  QuestionType valueOf(String name) => _$valueOf(name);
  BuiltSet<QuestionType> get values => _$values;
}

mixin _$QuestionTypeMixin {
  // ignore: non_constant_identifier_names
  _$QuestionTypeMeta get QuestionType => const _$QuestionTypeMeta();
}

Serializer<QuestionType> _$questionTypeSerializer = _$QuestionTypeSerializer();

class _$QuestionTypeSerializer implements PrimitiveSerializer<QuestionType> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'singleChoice': 'single_choice',
    'multipleChoice': 'multiple_choice',
    'shortText': 'short_text',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'single_choice': 'singleChoice',
    'multiple_choice': 'multipleChoice',
    'short_text': 'shortText',
  };

  @override
  final Iterable<Type> types = const <Type>[QuestionType];
  @override
  final String wireName = 'QuestionType';

  @override
  Object serialize(Serializers serializers, QuestionType object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  QuestionType deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      QuestionType.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
