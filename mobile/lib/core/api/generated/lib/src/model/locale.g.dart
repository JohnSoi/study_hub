// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'locale.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const Locale _$ru = const Locale._('ru');
const Locale _$en = const Locale._('en');

Locale _$valueOf(String name) {
  switch (name) {
    case 'ru':
      return _$ru;
    case 'en':
      return _$en;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<Locale> _$values = BuiltSet<Locale>(const <Locale>[
  _$ru,
  _$en,
]);

class _$LocaleMeta {
  const _$LocaleMeta();
  Locale get ru => _$ru;
  Locale get en => _$en;
  Locale valueOf(String name) => _$valueOf(name);
  BuiltSet<Locale> get values => _$values;
}

mixin _$LocaleMixin {
  // ignore: non_constant_identifier_names
  _$LocaleMeta get Locale => const _$LocaleMeta();
}

Serializer<Locale> _$localeSerializer = _$LocaleSerializer();

class _$LocaleSerializer implements PrimitiveSerializer<Locale> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'ru': 'ru',
    'en': 'en',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'ru': 'ru',
    'en': 'en',
  };

  @override
  final Iterable<Type> types = const <Type>[Locale];
  @override
  final String wireName = 'Locale';

  @override
  Object serialize(Serializers serializers, Locale object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  Locale deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      Locale.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
