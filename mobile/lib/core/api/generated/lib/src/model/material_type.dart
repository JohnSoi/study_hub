//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'material_type.g.dart';

class MaterialType extends EnumClass {

  /// Тип учебного материала.  Notes:     `file` требует ключ хранения файла; `text` и `link` — содержимое.  Examples:     >>> MaterialType.LINK.value     'link'
  @BuiltValueEnumConst(wireName: r'text')
  static const MaterialType text = _$text;
  /// Тип учебного материала.  Notes:     `file` требует ключ хранения файла; `text` и `link` — содержимое.  Examples:     >>> MaterialType.LINK.value     'link'
  @BuiltValueEnumConst(wireName: r'link')
  static const MaterialType link = _$link;
  /// Тип учебного материала.  Notes:     `file` требует ключ хранения файла; `text` и `link` — содержимое.  Examples:     >>> MaterialType.LINK.value     'link'
  @BuiltValueEnumConst(wireName: r'file')
  static const MaterialType file = _$file;

  static Serializer<MaterialType> get serializer => _$materialTypeSerializer;

  const MaterialType._(String name): super(name);

  static BuiltSet<MaterialType> get values => _$values;
  static MaterialType valueOf(String name) => _$valueOf(name);
}

/// Optionally, enum_class can generate a mixin to go with your enum for use
/// with Angular. It exposes your enum constants as getters. So, if you mix it
/// in to your Dart component class, the values become available to the
/// corresponding Angular template.
///
/// Trigger mixin generation by writing a line like this one next to your enum.
abstract class MaterialTypeMixin = Object with _$MaterialTypeMixin;

