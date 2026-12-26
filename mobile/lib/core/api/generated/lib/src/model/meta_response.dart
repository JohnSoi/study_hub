//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/app_version_info.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'meta_response.g.dart';

/// Ответ служебного эндпоинта метаданных API.  Attributes:     api_version: Версия API (`v1`).     min_app_version: Минимальные версии мобильного приложения по платформам.  Notes:     Мобильный клиент сравнивает свою версию с `min_app_version` своей платформы.  Examples:     >>> MetaResponse(api_version=\"v1\", min_app_version=AppVersionInfo(android=\"1.0.0\", ios=\"1.0.0\"))
///
/// Properties:
/// * [apiVersion] - Версия API.
/// * [minAppVersion] - Минимальные версии мобильных приложений.
@BuiltValue()
abstract class MetaResponse implements Built<MetaResponse, MetaResponseBuilder> {
  /// Версия API.
  @BuiltValueField(wireName: r'api_version')
  String get apiVersion;

  /// Минимальные версии мобильных приложений.
  @BuiltValueField(wireName: r'min_app_version')
  AppVersionInfo get minAppVersion;

  MetaResponse._();

  factory MetaResponse([void updates(MetaResponseBuilder b)]) = _$MetaResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(MetaResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<MetaResponse> get serializer => _$MetaResponseSerializer();
}

class _$MetaResponseSerializer implements PrimitiveSerializer<MetaResponse> {
  @override
  final Iterable<Type> types = const [MetaResponse, _$MetaResponse];

  @override
  final String wireName = r'MetaResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    MetaResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'api_version';
    yield serializers.serialize(
      object.apiVersion,
      specifiedType: const FullType(String),
    );
    yield r'min_app_version';
    yield serializers.serialize(
      object.minAppVersion,
      specifiedType: const FullType(AppVersionInfo),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    MetaResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required MetaResponseBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'api_version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.apiVersion = valueDes;
          break;
        case r'min_app_version':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(AppVersionInfo),
          ) as AppVersionInfo;
          result.minAppVersion.replace(valueDes);
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  MetaResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = MetaResponseBuilder();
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

