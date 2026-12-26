//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'guardian_link_create_request.g.dart';

/// Тело запроса создания связи «родитель/куратор — студент».  Attributes:     student_email: Email студента, с которым устанавливается связь.     relation: Тип родственной связи (по умолчанию `parent`).  Notes:     Создаёт связь в статусе `pending`; подтверждает её студент.  Examples:     >>> GuardianLinkCreateRequest(student_email=\"student@example.com\", relation=\"parent\")
///
/// Properties:
/// * [studentEmail] 
/// * [relation] 
@BuiltValue()
abstract class GuardianLinkCreateRequest implements Built<GuardianLinkCreateRequest, GuardianLinkCreateRequestBuilder> {
  @BuiltValueField(wireName: r'student_email')
  String get studentEmail;

  @BuiltValueField(wireName: r'relation')
  String? get relation;

  GuardianLinkCreateRequest._();

  factory GuardianLinkCreateRequest([void updates(GuardianLinkCreateRequestBuilder b)]) = _$GuardianLinkCreateRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(GuardianLinkCreateRequestBuilder b) => b
      ..relation = 'parent';

  @BuiltValueSerializer(custom: true)
  static Serializer<GuardianLinkCreateRequest> get serializer => _$GuardianLinkCreateRequestSerializer();
}

class _$GuardianLinkCreateRequestSerializer implements PrimitiveSerializer<GuardianLinkCreateRequest> {
  @override
  final Iterable<Type> types = const [GuardianLinkCreateRequest, _$GuardianLinkCreateRequest];

  @override
  final String wireName = r'GuardianLinkCreateRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    GuardianLinkCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'student_email';
    yield serializers.serialize(
      object.studentEmail,
      specifiedType: const FullType(String),
    );
    if (object.relation != null) {
      yield r'relation';
      yield serializers.serialize(
        object.relation,
        specifiedType: const FullType(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    GuardianLinkCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required GuardianLinkCreateRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'student_email':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentEmail = valueDes;
          break;
        case r'relation':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.relation = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  GuardianLinkCreateRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = GuardianLinkCreateRequestBuilder();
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

