//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//

import 'dart:async';

import 'package:built_value/json_object.dart';
import 'package:built_value/serializer.dart';
import 'package:dio/dio.dart';

import 'package:built_collection/built_collection.dart';
import 'package:studyhub_api/src/api_util.dart';
import 'package:studyhub_api/src/model/calendar_event_response.dart';
import 'package:studyhub_api/src/model/date.dart';
import 'package:studyhub_api/src/model/http_validation_error.dart';
import 'package:studyhub_api/src/model/lesson_meeting_link_request.dart';
import 'package:studyhub_api/src/model/lesson_response.dart';

class ScheduleApi {

  final Dio _dio;

  final Serializers _serializers;

  const ScheduleApi(this._dio, this._serializers);

  /// Занятия группы
  /// Возвращает занятия группы, доступные текущему пользователю.  Args:     group_id: UUID группы.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[LessonResponse]: Занятия группы в хронологическом порядке.  Raises:     NotFoundError: Если группа не видна пользователю.  Notes:     Доступ имеют сотрудники по правилам групп, студенты группы и их родители.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(f\&quot;/api/v1/groups/{group_id}/lessons\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [groupId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<LessonResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<LessonResponse>>> getGroupLessonsApiV1GroupsGroupIdLessonsGet({ 
    required String groupId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/groups/{group_id}/lessons'.replaceAll('{' r'group_id' '}', encodeQueryParameter(_serializers, groupId, const FullType(String)).toString());
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<LessonResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(LessonResponse)]),
      ) as BuiltList<LessonResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<LessonResponse>>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Календарь пользователя
  /// Возвращает занятия пользователя за диапазон дат с учётом его роли.  Args:     from_date: Начальная локальная дата диапазона.     to_date: Конечная локальная дата диапазона.     tz: Часовой пояс выдачи IANA.     current_user: Аутентифицированный пользователь.     session: Асинхронная сессия SQLAlchemy.  Returns:     list[CalendarEventResponse]: Элементы календаря пользователя.  Raises:     UnprocessableError: Если диапазон дат или часовой пояс некорректны.  Notes:     Студент видит свои группы, родитель — группы подопечных, преподаватель —     свои занятия, завуч — свои группы, директор/админ — доступные филиалы.  Examples:     &gt;&gt;&gt; response &#x3D; client.get(\&quot;/api/v1/calendar?from&#x3D;2027-01-01&amp;to&#x3D;2027-01-31&amp;tz&#x3D;UTC\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [from] 
  /// * [to] 
  /// * [tz] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [BuiltList<CalendarEventResponse>] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<BuiltList<CalendarEventResponse>>> getUserCalendarApiV1CalendarGet({ 
    required Date from,
    required Date to,
    String? tz = 'UTC',
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/calendar';
    final _options = Options(
      method: r'GET',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _queryParameters = <String, dynamic>{
      r'from': encodeQueryParameter(_serializers, from, const FullType(Date)),
      r'to': encodeQueryParameter(_serializers, to, const FullType(Date)),
      if (tz != null) r'tz': encodeQueryParameter(_serializers, tz, const FullType(String)),
    };

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      queryParameters: _queryParameters,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    BuiltList<CalendarEventResponse>? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(BuiltList, [FullType(CalendarEventResponse)]),
      ) as BuiltList<CalendarEventResponse>;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<BuiltList<CalendarEventResponse>>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Проведение занятия
  /// Отмечает занятие проведённым с проверкой строгого порядка тем.  Args:     lesson_id: UUID занятия.     current_user: Преподаватель группы или управляющий сотрудник.     session: Асинхронная сессия SQLAlchemy.  Returns:     LessonResponse: Проведённое занятие.  Raises:     NotFoundError: Если занятие не видно пользователю.     ForbiddenError: Если нет прав на проведение.     ConflictError: Если занятие не запланировано или тема не текущая         (&#x60;plan_order_violation&#x60;).  Notes:     После проведения текущей темы открывается следующая тема плана.  Examples:     &gt;&gt;&gt; response &#x3D; client.post(f\&quot;/api/v1/lessons/{lesson_id}/held\&quot;, headers&#x3D;headers)
  ///
  /// Parameters:
  /// * [lessonId] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [LessonResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<LessonResponse>> postMarkLessonHeldApiV1LessonsLessonIdHeldPost({ 
    required String lessonId,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/lessons/{lesson_id}/held'.replaceAll('{' r'lesson_id' '}', encodeQueryParameter(_serializers, lessonId, const FullType(String)).toString());
    final _options = Options(
      method: r'POST',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      validateStatus: validateStatus,
    );

    final _response = await _dio.request<Object>(
      _path,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    LessonResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(LessonResponse),
      ) as LessonResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<LessonResponse>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

  /// Публикация онлайн-ссылки занятия
  /// Публикует или изменяет онлайн-ссылку запланированного занятия.  Args:     lesson_id: UUID занятия.     payload: URL видеоконференции.     current_user: Преподаватель группы или управляющий сотрудник.     session: Асинхронная сессия SQLAlchemy.  Returns:     LessonResponse: Обновлённое занятие.  Raises:     NotFoundError: Если занятие не видно пользователю.     ForbiddenError: Если нет прав на изменение занятия.     ConflictError: Если занятие не запланировано.     InvalidUrlError: Если URL не прошёл валидацию.  Notes:     Фиксирует время публикации и пишет событие &#x60;lesson.meeting_link_published&#x60;.  Examples:     &gt;&gt;&gt; response &#x3D; client.put(     ...     f\&quot;/api/v1/lessons/{lesson_id}/meeting-link\&quot;,     ...     json&#x3D;{\&quot;meeting_url\&quot;: \&quot;https://meet.example.com/abc\&quot;},     ...     headers&#x3D;headers,     ... )
  ///
  /// Parameters:
  /// * [lessonId] 
  /// * [lessonMeetingLinkRequest] 
  /// * [cancelToken] - A [CancelToken] that can be used to cancel the operation
  /// * [headers] - Can be used to add additional headers to the request
  /// * [extras] - Can be used to add flags to the request
  /// * [validateStatus] - A [ValidateStatus] callback that can be used to determine request success based on the HTTP status of the response
  /// * [onSendProgress] - A [ProgressCallback] that can be used to get the send progress
  /// * [onReceiveProgress] - A [ProgressCallback] that can be used to get the receive progress
  ///
  /// Returns a [Future] containing a [Response] with a [LessonResponse] as data
  /// Throws [DioException] if API call or serialization fails
  Future<Response<LessonResponse>> putLessonMeetingLinkApiV1LessonsLessonIdMeetingLinkPut({ 
    required String lessonId,
    required LessonMeetingLinkRequest lessonMeetingLinkRequest,
    CancelToken? cancelToken,
    Map<String, dynamic>? headers,
    Map<String, dynamic>? extra,
    ValidateStatus? validateStatus,
    ProgressCallback? onSendProgress,
    ProgressCallback? onReceiveProgress,
  }) async {
    final _path = r'/api/v1/lessons/{lesson_id}/meeting-link'.replaceAll('{' r'lesson_id' '}', encodeQueryParameter(_serializers, lessonId, const FullType(String)).toString());
    final _options = Options(
      method: r'PUT',
      headers: <String, dynamic>{
        ...?headers,
      },
      extra: <String, dynamic>{
        'secure': <Map<String, String>>[],
        ...?extra,
      },
      contentType: 'application/json',
      validateStatus: validateStatus,
    );

    dynamic _bodyData;

    try {
      const _type = FullType(LessonMeetingLinkRequest);
      _bodyData = _serializers.serialize(lessonMeetingLinkRequest, specifiedType: _type);

    } catch(error, stackTrace) {
      throw DioException(
         requestOptions: _options.compose(
          _dio.options,
          _path,
        ),
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    final _response = await _dio.request<Object>(
      _path,
      data: _bodyData,
      options: _options,
      cancelToken: cancelToken,
      onSendProgress: onSendProgress,
      onReceiveProgress: onReceiveProgress,
    );

    LessonResponse? _responseData;

    try {
      final rawResponse = _response.data;
      _responseData = rawResponse == null ? null : _serializers.deserialize(
        rawResponse,
        specifiedType: const FullType(LessonResponse),
      ) as LessonResponse;

    } catch (error, stackTrace) {
      throw DioException(
        requestOptions: _response.requestOptions,
        response: _response,
        type: DioExceptionType.unknown,
        error: error,
        stackTrace: stackTrace,
      );
    }

    return Response<LessonResponse>(
      data: _responseData,
      headers: _response.headers,
      isRedirect: _response.isRedirect,
      requestOptions: _response.requestOptions,
      redirects: _response.redirects,
      statusCode: _response.statusCode,
      statusMessage: _response.statusMessage,
      extra: _response.extra,
    );
  }

}
