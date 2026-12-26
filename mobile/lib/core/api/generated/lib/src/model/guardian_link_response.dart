//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/guardian_link_status.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'guardian_link_response.g.dart';

/// Представление связи «родитель/куратор — студент».  Attributes:     id: UUID связи.     guardian_id: UUID родителя или куратора.     guardian_full_name: Полное имя родителя или куратора.     student_id: UUID студента.     student_full_name: Полное имя студента.     relation: Тип родственной связи.     status: Статус связи (`pending`/`active`/`revoked`).     confirmed_at: Время подтверждения связи студентом (UTC) или `null`.     created_at: Время создания связи (UTC).  Notes:     Персональные данные ограничены ФИО участников; пары «родитель — студент»     уникальны среди активных и ожидающих подтверждения связей.  Examples:     >>> GuardianLinkResponse(...)
///
/// Properties:
/// * [id] 
/// * [guardianId] 
/// * [guardianFullName] 
/// * [studentId] 
/// * [studentFullName] 
/// * [relation] 
/// * [status] 
/// * [confirmedAt] 
/// * [createdAt] 
@BuiltValue()
abstract class GuardianLinkResponse implements Built<GuardianLinkResponse, GuardianLinkResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'guardian_id')
  String get guardianId;

  @BuiltValueField(wireName: r'guardian_full_name')
  String get guardianFullName;

  @BuiltValueField(wireName: r'student_id')
  String get studentId;

  @BuiltValueField(wireName: r'student_full_name')
  String get studentFullName;

  @BuiltValueField(wireName: r'relation')
  String get relation;

  @BuiltValueField(wireName: r'status')
  GuardianLinkStatus get status;
  // enum statusEnum {  pending,  active,  revoked,  };

  @BuiltValueField(wireName: r'confirmed_at')
  DateTime? get confirmedAt;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  GuardianLinkResponse._();

  factory GuardianLinkResponse([void updates(GuardianLinkResponseBuilder b)]) = _$GuardianLinkResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(GuardianLinkResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<GuardianLinkResponse> get serializer => _$GuardianLinkResponseSerializer();
}

class _$GuardianLinkResponseSerializer implements PrimitiveSerializer<GuardianLinkResponse> {
  @override
  final Iterable<Type> types = const [GuardianLinkResponse, _$GuardianLinkResponse];

  @override
  final String wireName = r'GuardianLinkResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    GuardianLinkResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'guardian_id';
    yield serializers.serialize(
      object.guardianId,
      specifiedType: const FullType(String),
    );
    yield r'guardian_full_name';
    yield serializers.serialize(
      object.guardianFullName,
      specifiedType: const FullType(String),
    );
    yield r'student_id';
    yield serializers.serialize(
      object.studentId,
      specifiedType: const FullType(String),
    );
    yield r'student_full_name';
    yield serializers.serialize(
      object.studentFullName,
      specifiedType: const FullType(String),
    );
    yield r'relation';
    yield serializers.serialize(
      object.relation,
      specifiedType: const FullType(String),
    );
    yield r'status';
    yield serializers.serialize(
      object.status,
      specifiedType: const FullType(GuardianLinkStatus),
    );
    yield r'confirmed_at';
    yield object.confirmedAt == null ? null : serializers.serialize(
      object.confirmedAt,
      specifiedType: const FullType.nullable(DateTime),
    );
    yield r'created_at';
    yield serializers.serialize(
      object.createdAt,
      specifiedType: const FullType(DateTime),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    GuardianLinkResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required GuardianLinkResponseBuilder result,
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
        case r'guardian_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.guardianId = valueDes;
          break;
        case r'guardian_full_name':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.guardianFullName = valueDes;
          break;
        case r'student_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentId = valueDes;
          break;
        case r'student_full_name':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.studentFullName = valueDes;
          break;
        case r'relation':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.relation = valueDes;
          break;
        case r'status':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(GuardianLinkStatus),
          ) as GuardianLinkStatus;
          result.status = valueDes;
          break;
        case r'confirmed_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(DateTime),
          ) as DateTime?;
          if (valueDes == null) continue;
          result.confirmedAt = valueDes;
          break;
        case r'created_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.createdAt = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  GuardianLinkResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = GuardianLinkResponseBuilder();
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

