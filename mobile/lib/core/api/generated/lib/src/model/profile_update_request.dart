//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/locale.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'profile_update_request.g.dart';

/// Тело запроса обновления собственного профиля пользователя.  Attributes:     full_name: Новое полное имя (1–200 символов).     locale: Новая локаль интерфейса (`ru` или `en`).  Notes:     Нужно передать хотя бы одно из полей.  Examples:     >>> ProfileUpdateRequest(full_name=\"Иван Иванов\")
///
/// Properties:
/// * [fullName] 
/// * [locale] 
@BuiltValue()
abstract class ProfileUpdateRequest implements Built<ProfileUpdateRequest, ProfileUpdateRequestBuilder> {
  @BuiltValueField(wireName: r'full_name')
  String? get fullName;

  @BuiltValueField(wireName: r'locale')
  Locale? get locale;
  // enum localeEnum {  ru,  en,  };

  ProfileUpdateRequest._();

  factory ProfileUpdateRequest([void updates(ProfileUpdateRequestBuilder b)]) = _$ProfileUpdateRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(ProfileUpdateRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<ProfileUpdateRequest> get serializer => _$ProfileUpdateRequestSerializer();
}

class _$ProfileUpdateRequestSerializer implements PrimitiveSerializer<ProfileUpdateRequest> {
  @override
  final Iterable<Type> types = const [ProfileUpdateRequest, _$ProfileUpdateRequest];

  @override
  final String wireName = r'ProfileUpdateRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    ProfileUpdateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    if (object.fullName != null) {
      yield r'full_name';
      yield serializers.serialize(
        object.fullName,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.locale != null) {
      yield r'locale';
      yield serializers.serialize(
        object.locale,
        specifiedType: const FullType.nullable(Locale),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    ProfileUpdateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required ProfileUpdateRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'full_name':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.fullName = valueDes;
          break;
        case r'locale':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(Locale),
          ) as Locale?;
          if (valueDes == null) continue;
          result.locale = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  ProfileUpdateRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = ProfileUpdateRequestBuilder();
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

