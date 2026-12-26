//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/model/attendance_mark_input.dart';
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'attendance_bulk_upsert_request.g.dart';

/// Тело массовой отметки посещаемости занятия.  Attributes:     items: Список отметок студентов.     reason: Причина исправления отметок за пределами окна редактирования.  Notes:     Пара `student_id` должна быть уникальной в пределах запроса. Причина     обязательна, если преподаватель/завуч исправляет отметку позже     `ATTENDANCE_EDIT_WINDOW_HOURS`, для завуча, директора и админа.  Examples:     >>> AttendanceBulkUpsertRequest(     ...     items=[AttendanceMarkInput(student_id=student_id, status=\"present\")]     ... )
///
/// Properties:
/// * [items] 
/// * [reason] 
@BuiltValue()
abstract class AttendanceBulkUpsertRequest implements Built<AttendanceBulkUpsertRequest, AttendanceBulkUpsertRequestBuilder> {
  @BuiltValueField(wireName: r'items')
  BuiltList<AttendanceMarkInput> get items;

  @BuiltValueField(wireName: r'reason')
  String? get reason;

  AttendanceBulkUpsertRequest._();

  factory AttendanceBulkUpsertRequest([void updates(AttendanceBulkUpsertRequestBuilder b)]) = _$AttendanceBulkUpsertRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AttendanceBulkUpsertRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<AttendanceBulkUpsertRequest> get serializer => _$AttendanceBulkUpsertRequestSerializer();
}

class _$AttendanceBulkUpsertRequestSerializer implements PrimitiveSerializer<AttendanceBulkUpsertRequest> {
  @override
  final Iterable<Type> types = const [AttendanceBulkUpsertRequest, _$AttendanceBulkUpsertRequest];

  @override
  final String wireName = r'AttendanceBulkUpsertRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AttendanceBulkUpsertRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'items';
    yield serializers.serialize(
      object.items,
      specifiedType: const FullType(BuiltList, [FullType(AttendanceMarkInput)]),
    );
    if (object.reason != null) {
      yield r'reason';
      yield serializers.serialize(
        object.reason,
        specifiedType: const FullType.nullable(String),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    AttendanceBulkUpsertRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AttendanceBulkUpsertRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'items':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(BuiltList, [FullType(AttendanceMarkInput)]),
          ) as BuiltList<AttendanceMarkInput>;
          result.items.replace(valueDes);
          break;
        case r'reason':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.reason = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AttendanceBulkUpsertRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AttendanceBulkUpsertRequestBuilder();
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

