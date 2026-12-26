//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'assignment_create_request.g.dart';

/// Тело запроса создания задания группы.  Attributes:     title: Название задания (1–200 символов).     description: Необязательное описание задания.     plan_item_id: Необязательный UUID темы учебного плана курса группы.     due_at: Срок сдачи задания (UTC или с часовым поясом).     max_score: Максимальный балл (положительный, по умолчанию 100).     allow_late: Разрешает ли сдачу после `due_at`.  Notes:     Тема плана должна принадлежать курсу группы.  Examples:     >>> AssignmentCreateRequest(title=\"Эссе\", due_at=\"2027-02-01T18:00:00Z\", max_score=10)
///
/// Properties:
/// * [title] 
/// * [description] 
/// * [planItemId] 
/// * [dueAt] 
/// * [maxScore] 
/// * [allowLate] 
@BuiltValue()
abstract class AssignmentCreateRequest implements Built<AssignmentCreateRequest, AssignmentCreateRequestBuilder> {
  @BuiltValueField(wireName: r'title')
  String get title;

  @BuiltValueField(wireName: r'description')
  String? get description;

  @BuiltValueField(wireName: r'plan_item_id')
  String? get planItemId;

  @BuiltValueField(wireName: r'due_at')
  DateTime get dueAt;

  @BuiltValueField(wireName: r'max_score')
  int? get maxScore;

  @BuiltValueField(wireName: r'allow_late')
  bool? get allowLate;

  AssignmentCreateRequest._();

  factory AssignmentCreateRequest([void updates(AssignmentCreateRequestBuilder b)]) = _$AssignmentCreateRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(AssignmentCreateRequestBuilder b) => b
      ..maxScore = 100
      ..allowLate = false;

  @BuiltValueSerializer(custom: true)
  static Serializer<AssignmentCreateRequest> get serializer => _$AssignmentCreateRequestSerializer();
}

class _$AssignmentCreateRequestSerializer implements PrimitiveSerializer<AssignmentCreateRequest> {
  @override
  final Iterable<Type> types = const [AssignmentCreateRequest, _$AssignmentCreateRequest];

  @override
  final String wireName = r'AssignmentCreateRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    AssignmentCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'title';
    yield serializers.serialize(
      object.title,
      specifiedType: const FullType(String),
    );
    if (object.description != null) {
      yield r'description';
      yield serializers.serialize(
        object.description,
        specifiedType: const FullType.nullable(String),
      );
    }
    if (object.planItemId != null) {
      yield r'plan_item_id';
      yield serializers.serialize(
        object.planItemId,
        specifiedType: const FullType.nullable(String),
      );
    }
    yield r'due_at';
    yield serializers.serialize(
      object.dueAt,
      specifiedType: const FullType(DateTime),
    );
    if (object.maxScore != null) {
      yield r'max_score';
      yield serializers.serialize(
        object.maxScore,
        specifiedType: const FullType(int),
      );
    }
    if (object.allowLate != null) {
      yield r'allow_late';
      yield serializers.serialize(
        object.allowLate,
        specifiedType: const FullType(bool),
      );
    }
  }

  @override
  Object serialize(
    Serializers serializers,
    AssignmentCreateRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required AssignmentCreateRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'title':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.title = valueDes;
          break;
        case r'description':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.description = valueDes;
          break;
        case r'plan_item_id':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType.nullable(String),
          ) as String?;
          if (valueDes == null) continue;
          result.planItemId = valueDes;
          break;
        case r'due_at':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(DateTime),
          ) as DateTime;
          result.dueAt = valueDes;
          break;
        case r'max_score':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(int),
          ) as int;
          result.maxScore = valueDes;
          break;
        case r'allow_late':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(bool),
          ) as bool;
          result.allowLate = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  AssignmentCreateRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = AssignmentCreateRequestBuilder();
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

