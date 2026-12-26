//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

// ignore_for_file: unused_element
import 'package:built_value/built_value.dart';
import 'package:built_value/serializer.dart';

part 'lesson_meeting_link_request.g.dart';

/// Тело запроса публикации или изменения онлайн-ссылки занятия.  Attributes:     meeting_url: URL видеоконференции.  Notes:     Ссылка проверяется валидатором URL и фиксируется время публикации.  Examples:     >>> LessonMeetingLinkRequest(meeting_url=\"https://meet.example.com/abc\")
///
/// Properties:
/// * [meetingUrl] 
@BuiltValue()
abstract class LessonMeetingLinkRequest implements Built<LessonMeetingLinkRequest, LessonMeetingLinkRequestBuilder> {
  @BuiltValueField(wireName: r'meeting_url')
  String get meetingUrl;

  LessonMeetingLinkRequest._();

  factory LessonMeetingLinkRequest([void updates(LessonMeetingLinkRequestBuilder b)]) = _$LessonMeetingLinkRequest;

  @BuiltValueHook(initializeBuilder: true)
  static void _defaults(LessonMeetingLinkRequestBuilder b) => b;

  @BuiltValueSerializer(custom: true)
  static Serializer<LessonMeetingLinkRequest> get serializer => _$LessonMeetingLinkRequestSerializer();
}

class _$LessonMeetingLinkRequestSerializer implements PrimitiveSerializer<LessonMeetingLinkRequest> {
  @override
  final Iterable<Type> types = const [LessonMeetingLinkRequest, _$LessonMeetingLinkRequest];

  @override
  final String wireName = r'LessonMeetingLinkRequest';

  Iterable<Object?> _serializeProperties(
    Serializers serializers,
    LessonMeetingLinkRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) sync* {
    yield r'meeting_url';
    yield serializers.serialize(
      object.meetingUrl,
      specifiedType: const FullType(String),
    );
  }

  @override
  Object serialize(
    Serializers serializers,
    LessonMeetingLinkRequest object, {
    FullType specifiedType = FullType.unspecified,
  }) {
    return _serializeProperties(serializers, object, specifiedType: specifiedType).toList();
  }

  void _deserializeProperties(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
    required List<Object?> serializedList,
    required LessonMeetingLinkRequestBuilder result,
    required List<Object?> unhandled,
  }) {
    for (var i = 0; i < serializedList.length; i += 2) {
      final key = serializedList[i] as String;
      final value = serializedList[i + 1];
      switch (key) {
        case r'meeting_url':
          final valueDes = serializers.deserialize(
            value,
            specifiedType: const FullType(String),
          ) as String;
          result.meetingUrl = valueDes;
          break;
        default:
          unhandled.add(key);
          unhandled.add(value);
          break;
      }
    }
  }

  @override
  LessonMeetingLinkRequest deserialize(
    Serializers serializers,
    Object serialized, {
    FullType specifiedType = FullType.unspecified,
  }) {
    final result = LessonMeetingLinkRequestBuilder();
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

