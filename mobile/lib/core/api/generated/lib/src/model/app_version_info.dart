//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'app_version_info.g.dart';

/// Минимальные поддерживаемые версии мобильного приложения по платформам.  Attributes:     android: Минимальная версия приложения для Android.     ios: Минимальная версия приложения для iOS.  Notes:     Значения берутся из `MIN_APP_VERSION_ANDROID` и `MIN_APP_VERSION_IOS`.  Examples:     >>> AppVersionInfo(android=\"1.0.0\", ios=\"1.0.0\")
///
/// Properties:
/// * [android] - Минимальная версия для Android.
/// * [ios] - Минимальная версия для iOS.
@BuiltValue()
abstract class AppVersionInfo implements Built<AppVersionInfo, AppVersionInfoBuilder> {
  /// Минимальная версия для Android.
  @BuiltValueField(wireName: r'android')
  String get android;

  /// Минимальная версия для iOS.
  @BuiltValueField(wireName: r'ios')
  String get ios;

  AppVersionInfo._();

  factory AppVersionInfo([void updates(AppVersionInfoBuilder b)]) = _$AppVersionInfo;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AppVersionInfoBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AppVersionInfo> get serializer => _$AppVersionInfoSerializer();
}

class _$AppVersionInfoSerializer implements PrimitiveSerializer<AppVersionInfo> {
  @override
  final Iterable<Type> types = const [AppVersionInfo, _$AppVersionInfo];

  @override
  final String wireName = r'AppVersionInfo';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AppVersionInfo object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'android';
    yield serializers.serialize(
      object.android,
      specifiedType: const FullType(String),
    );
    yield r'ios';
    yield serializers.serialize(
      object.ios,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    AppVersionInfo object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AppVersionInfoBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'android':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.android = valueDes;
          break;
        case r'ios':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.ios = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AppVersionInfo deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AppVersionInfoBuilder();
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

