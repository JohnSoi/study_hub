//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/material_type.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'material_response.g.dart';

/// Представление учебного материала группы.  Attributes:     id: UUID материала.     group_id: UUID группы.     module_id: UUID модуля курса или `null`.     plan_item_id: UUID темы учебного плана или `null`.     type: Тип материала (`text`/`link`/`file`).     title: Название материала.     content: Текст или ссылка (для `file` — `null`).     original_filename: Исходное имя файла для типа `file`.     mime_type: MIME-тип файла для типа `file`.     size_bytes: Размер файла в байтах для типа `file`.     created_by: UUID автора материала.     created_via: Источник создания записи.     created_at: Время создания записи (UTC).     updated_at: Время последнего изменения записи (UTC).  Notes:     Ключ хранения файла `file_key` наружу не отдаётся; скачивание идёт     через авторизованный эндпоинт `/materials/{id}/download`.  Examples:     >>> MaterialResponse.model_validate(material)
///
/// Properties:
/// * [id] 
/// * [groupId] 
/// * [moduleId] 
/// * [planItemId] 
/// * [type] 
/// * [title] 
/// * [content] 
/// * [originalFilename] 
/// * [mimeType] 
/// * [sizeBytes] 
/// * [createdBy] 
/// * [createdVia] 
/// * [createdAt] 
/// * [updatedAt] 
@BuiltValue()
abstract class MaterialResponse implements Built<MaterialResponse, MaterialResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'group_id')
  String get groupId;

  @BuiltValueField(wireName: r'module_id')
  String? get moduleId;

  @BuiltValueField(wireName: r'plan_item_id')
  String? get planItemId;

  @BuiltValueField(wireName: r'type')
  MaterialType get type;
  // enum typeEnum {  text,  link,  file,  };

  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'content')
  String? get content;

  @BuiltValueField(wireName: r'original_filename')
  String? get originalFilename;

  @BuiltValueField(wireName: r'mime_type')
  String? get mimeType;

  @BuiltValueField(wireName: r'size_bytes')
  int? get sizeBytes;

  @BuiltValueField(wireName: r'created_by')
  String? get createdBy;

  @BuiltValueField(wireName: r'created_via')
  String get createdVia;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  @BuiltValueField(wireName: r'updated_at')
  DateTime get updatedAt;

  MaterialResponse._();

  factory MaterialResponse([void updates(MaterialResponseBuilder b)]) = _$MaterialResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(MaterialResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<MaterialResponse> get serializer => _$MaterialResponseSerializer();
}

class _$MaterialResponseSerializer implements PrimitiveSerializer<MaterialResponse> {
  @override
  final Iterable<Type> types = const [MaterialResponse, _$MaterialResponse];

  @override
  final String wireName = r'MaterialResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    MaterialResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'group_id';
    yield serializers.serialize(
      object.groupId,
      specifiedType: const FullType(String),
    );
    yield r'module_id';
    yield object.moduleId == null ? null : serializers.serialize(
      object.moduleId,
      specifiedType: const FullType.nullable(String),
    );
    yield r'plan_item_id';
    yield object.planItemId == null ? null : serializers.serialize(
      object.planItemId,
      specifiedType: const FullType.nullable(String),
    );
    yield r'type';
    yield serializers.serialize(
      object.type,
      specifiedType: const FullType(MaterialType),
    );
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    yield r'content';
    yield object.content == null ? null : serializers.serialize(
      object.content,
      specifiedType: const FullType.nullable(String),
    );
    yield r'original_filename';
    yield object.originalFilename == null ? null : serializers.serialize(
      object.originalFilename,
      specifiedType: const FullType.nullable(String),
    );
    yield r'mime_type';
    yield object.mimeType == null ? null : serializers.serialize(
      object.mimeType,
      specifiedType: const FullType.nullable(String),
    );
    yield r'size_bytes';
    yield object.sizeBytes == null ? null : serializers.serialize(
      object.sizeBytes,
      specifiedType: const FullType.nullable(int),
    );
    yield r'created_by';
    yield object.createdBy == null ? null : serializers.serialize(
      object.createdBy,
      specifiedType: const FullType.nullable(String),
    );
    yield r'created_via';
    yield serializers.serialize(
      object.createdVia,
      specifiedType: const FullType(String),
    );
    yield r'created_at';
    yield serializers.serialize(
      object.createdAt,
      specifiedType: const FullType(DateTime),
    );
    yield r'updated_at';
    yield serializers.serialize(
      object.updatedAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    MaterialResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required MaterialResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.id = valueDes;
          break;
        case r'group_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.groupId = valueDes;
          break;
        case r'module_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.moduleId = valueDes;
          break;
        case r'plan_item_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.planItemId = valueDes;
          break;
        case r'type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(MaterialType),
          ) as MaterialType;
          result.type = valueDes;
          break;
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'content':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.content = valueDes;
          break;
        case r'original_filename':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.originalFilename = valueDes;
          break;
        case r'mime_type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.mimeType = valueDes;
          break;
        case r'size_bytes':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(int),
          ) as int?;
          if (valueDes == null) continue;
          result.sizeBytes = valueDes;
          break;
        case r'created_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.createdBy = valueDes;
          break;
        case r'created_via':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.createdVia = valueDes;
          break;
        case r'created_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.createdAt = valueDes;
          break;
        case r'updated_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.updatedAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  MaterialResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = MaterialResponseBuilder();
    final serializedList = (serialized as Iterable<Object?>).toList();
    final unhandled = <Object?>[];
    _deserializeProperties(
      serializers,
      serialized,
      specifiedType: specifiedType,
      serializedList: serializedList,
      unhandled: unhandled,
      result: result,
    );
    return result.build();
  }
}

