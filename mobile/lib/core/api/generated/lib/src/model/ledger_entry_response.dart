//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:studyhub_api/src/model/ledger_entry_type.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'ledger_entry_response.g.dart';

/// Представление записи append-only журнала списаний абонемента.  Attributes:     id: UUID записи журнала.     subscription_id: UUID абонемента.     type: Тип записи (`attendance_charge`/`refund`/`adjustment`/`transfer_out`).     lessons_delta: Изменение использованных занятий (положительное — списание).     reference: Ссылка на связанную сущность (например, `attendance:{uuid}`).     created_by: UUID пользователя, создавшего запись.     created_at: Время создания записи (UTC).  Notes:     Журнал не изменяется и не удаляется; исправления создают компенсирующие записи.  Examples:     >>> LedgerEntryResponse.model_validate(entry)
///
/// Properties:
/// * [id] 
/// * [subscriptionId] 
/// * [type] 
/// * [lessonsDelta] 
/// * [reference] 
/// * [createdBy] 
/// * [createdAt] 
@BuiltValue()
abstract class LedgerEntryResponse implements Built<LedgerEntryResponse, LedgerEntryResponseBuilder> {
  @BuiltValueField(wireName: r'id')
  String get id;

  @BuiltValueField(wireName: r'subscription_id')
  String get subscriptionId;

  @BuiltValueField(wireName: r'type')
  LedgerEntryType get type;
  // enum typeEnum {  attendance_charge,  refund,  adjustment,  transfer_out,  };

  @BuiltValueField(wireName: r'lessons_delta')
  int get lessonsDelta;

  @BuiltValueField(wireName: r'reference')
  String? get reference;

  @BuiltValueField(wireName: r'created_by')
  String? get createdBy;

  @BuiltValueField(wireName: r'created_at')
  DateTime get createdAt;

  LedgerEntryResponse._();

  factory LedgerEntryResponse([void updates(LedgerEntryResponseBuilder b)]) = _$LedgerEntryResponse;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(LedgerEntryResponseBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<LedgerEntryResponse> get serializer => _$LedgerEntryResponseSerializer();
}

class _$LedgerEntryResponseSerializer implements PrimitiveSerializer<LedgerEntryResponse> {
  @override
  final Iterable<Type> types = const [LedgerEntryResponse, _$LedgerEntryResponse];

  @override
  final String wireName = r'LedgerEntryResponse';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    LedgerEntryResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'id';
    yield serializers.serialize(
      object.id,
      specifiedType: const FullType(String),
    );
    yield r'subscription_id';
    yield serializers.serialize(
      object.subscriptionId,
      specifiedType: const FullType(String),
    );
    yield r'type';
    yield serializers.serialize(
      object.type,
      specifiedType: const FullType(LedgerEntryType),
    );
    yield r'lessons_delta';
    yield serializers.serialize(
      object.lessonsDelta,
      specifiedType: const FullType(int),
    );
    yield r'reference';
    yield object.reference == null ? null : serializers.serialize(
      object.reference,
      specifiedType: const FullType.nullable(String),
    );
    yield r'created_by';
    yield object.createdBy == null ? null : serializers.serialize(
      object.createdBy,
      specifiedType: const FullType.nullable(String),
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
    LedgerEntryResponse object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required LedgerEntryResponseBuilder result,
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
        case r'subscription_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.subscriptionId = valueDes;
          break;
        case r'type':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(LedgerEntryType),
          ) as LedgerEntryType;
          result.type = valueDes;
          break;
        case r'lessons_delta':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.lessonsDelta = valueDes;
          break;
        case r'reference':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.reference = valueDes;
          break;
        case r'created_by':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.createdBy = valueDes;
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
  LedgerEntryResponse deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = LedgerEntryResponseBuilder();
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

