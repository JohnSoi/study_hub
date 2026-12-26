// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'material_type.dart';

// **************************************************************************
// BuiltValueGenerator
// **************************************************************************

const MaterialType _$text = const MaterialType._('text');
const MaterialType _$link = const MaterialType._('link');
const MaterialType _$file = const MaterialType._('file');

MaterialType _$valueOf(String name) {
  switch (name) {
    case 'text':
      return _$text;
    case 'link':
      return _$link;
    case 'file':
      return _$file;
    default:
      throw ArgumentError(name);
  }
}

final BuiltSet<MaterialType> _$values =
    BuiltSet<MaterialType>(const <MaterialType>[
  _$text,
  _$link,
  _$file,
]);

class _$MaterialTypeMeta {
  const _$MaterialTypeMeta();
  MaterialType get text => _$text;
  MaterialType get link => _$link;
  MaterialType get file => _$file;
  MaterialType valueOf(String name) => _$valueOf(name);
  BuiltSet<MaterialType> get values => _$values;
}

mixin _$MaterialTypeMixin {
  // ignore: non_constant_identifier_names
  _$MaterialTypeMeta get MaterialType => const _$MaterialTypeMeta();
}

Serializer<MaterialType> _$materialTypeSerializer = _$MaterialTypeSerializer();

class _$MaterialTypeSerializer implements PrimitiveSerializer<MaterialType> {
  static const Map<String, Object> _toWire = const <String, Object>{
    'text': 'text',
    'link': 'link',
    'file': 'file',
  };
  static const Map<Object, String> _fromWire = const <Object, String>{
    'text': 'text',
    'link': 'link',
    'file': 'file',
  };

  @override
  final Iterable<Type> types = const <Type>[MaterialType];
  @override
  final String wireName = 'MaterialType';

  @override
  Object serialize(Serializers serializers, MaterialType object,
          {FullType specifiedType = FullType.unspecified}) =>
      _toWire[object.name] ?? object.name;

  @override
  MaterialType deserialize(Serializers serializers, Object serialized,
          {FullType specifiedType = FullType.unspecified}) =>
      MaterialType.valueOf(
          _fromWire[serialized] ?? (serialized is String ? serialized : ''));
}

// ignore_for_file: deprecated_member_use_from_same_package,type=lint
